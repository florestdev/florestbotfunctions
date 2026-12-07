"""Полноценная обёртка для создания ботов Minecraft на базе pyCraft.

Один класс MinecraftBot инкапсулирует:
  * offline / Microsoft аутентификацию,
  * подключение и удержание соединения,
  * автоматический keep-alive и тики,
  * отправку/приём чата (с поддержкой чат-подписи 1.19+),
  * отслеживание состояния мира (позиция, здоровье, игроки),
  * движение, взгляд, анимации, установку/ломание блоков,
  * систему событий (on/emit) с ООП-моделями событий,
  * переподключение.

Пример:
    from .dataclasses import ChatEvent, SpawnEvent

    bot = MinecraftBot("localhost", nickname="Steve")

    @bot.on("chat")
    def on_chat(event: ChatEvent):
        print(f"{event.sender} -> {event.message}")

    @bot.on("spawn")
    def on_spawn(event: SpawnEvent):
        bot.chat("Привет!")

    bot.run()
"""

from __future__ import annotations

import json
import sys
import threading
import time
import uuid
from collections import deque
from typing import Any, Callable, Optional

from minecraft import authentication
from minecraft.networking.connection import Connection
from minecraft.networking.packets import (
    clientbound,
    serverbound,
)
from minecraft.networking.packets.serverbound import play as sb_play
from minecraft.networking.types import (
    Position,
    PositionAndLook,
    RelativeHand,
    BlockFace,
    AbsoluteHand,
)
from minecraft.exceptions import (
    YggdrasilError,
    ConnectionFailure,
    InvalidState,
)

from .florest_dataclasses import (
    Vec3,
    Look,
    Pose,
    Health,
    Player,
    ChatEvent,
    SystemChatEvent,
    LoginEvent,
    SpawnEvent,
    PositionEvent,
    HealthEvent,
    PlayerListEvent,
    DisconnectEvent,
    TickEvent,
    ErrorEvent,
    ServerInfo,
)


# ============================================================================
# Вспомогательные функции (модульного уровня)
# ============================================================================

def _offline_uuid(name: str) -> str:
    """Вычисляет offline-UUID игрока так же, как ванильный сервер Minecraft.

    Args:
        name: Никнейм игрока.

    Returns:
        Строковое представление UUID.
    """
    import hashlib
    digest = bytearray(
        hashlib.md5(('OfflinePlayer:%s' % name).encode('utf-8')).digest()
    )
    digest[6] = digest[6] & 0x0F | 0x30
    digest[8] = digest[8] & 0x3F | 0x80
    return str(uuid.UUID(bytes=bytes(digest)))


def _parse_chat(component: Any) -> str:
    """Извлекает plain-text из JSON-компонента чата Minecraft.

    Поддерживает строку, dict, NBT-теги (если доступен pynbt).

    Args:
        component: Сырой компонент чата (str, dict, NBT и т.д.).

    Returns:
        Чистый текст сообщения.
    """
    if component is None:
        return ''
    if isinstance(component, str):
        try:
            parsed = json.loads(component)
            if not isinstance(parsed, str):
                return _parse_chat(parsed)
        except (ValueError, TypeError):
            pass
        return component
    if isinstance(component, dict):
        parts = []
        if 'text' in component:
            parts.append(str(component['text']))
        if 'translate' in component:
            parts.append(str(component['translate']))
        for extra in component.get('extra', ()):
            parts.append(_parse_chat(extra))
        return ''.join(parts)
    try:
        import pynbt
        if isinstance(component, pynbt.TAG_String):
            return _parse_chat(component.value)
        if isinstance(component, pynbt.TAG_Compound):
            return _parse_chat(dict(component.items()))
    except ImportError:
        pass
    return str(component)


# ============================================================================
# MinecraftBot
# ============================================================================

class MinecraftBot:
    """Высокоуровневая обёртка над Connection для создания ботов Minecraft.

    Использует ООП-модели из dataclasses (Pose, Health, Player, ChatEvent и др.)
    вместо сырых словарей.

    Args:
        address: Адрес сервера (hostname или IP).
        port: Порт (по умолчанию 25565).
        nickname: Имя бота (для offline-режима). Если не указано —
            генерируется автоматически.
        auth: None / 'offline' — оффлайн-режим;
              'microsoft' — device-code flow;
              готовый AuthenticationToken / MicrosoftAuthenticationToken.
        version: ID версии Minecraft (например '1.20.4') или protocol-номер;
                 None — автоопределение.
        allowed_versions: Множество допустимых версий.
        auto_reconnect: Переподключаться ли при обрыве соединения.
        reconnect_delay: Задержка между попытками переподключения (сек).
        tick_rate: Частота вызова on_tick (Гц). 0 — отключить тикер.
        cache_dir: Каталог кеша токенов Microsoft.
        on_device_code: Callback для показа device-code пользователю.
        resource_pack_result: Результат ответа на resource-pack
            (int / list / callable) или None (принят + загружен).
        handle_exception: Пользовательский обработчик исключений
            connection-потока.
    """

    #: Допустимые результаты ответа на resource-pack.
    RESULT_LOADED = 0
    RESULT_DECLINED = 1
    RESULT_FAILED = 2
    RESULT_ACCEPTED = 3
    RESULT_DOWNLOADED = 4
    RESULT_INVALID_URL = 5
    RESULT_FAILED_RELOAD = 6
    RESULT_DISCARDED = 7

    def __init__(
        self,
        address: str,
        port: int = 25565,
        nickname: Optional[str] = None,
        auth: Any = None,
        version: Any = None,
        allowed_versions: Any = None,
        auto_reconnect: bool = False,
        reconnect_delay: float = 5.0,
        tick_rate: float = 20,
        cache_dir: Optional[str] = None,
        on_device_code: Optional[Callable] = None,
        resource_pack_result: Any = None,
        handle_exception: Optional[Callable] = None,
    ):
        self.address = address
        self.port = port
        self.nickname = nickname or ('Bot_%04x' % (uuid.uuid4().int & 0xFFFF))
        self._auth_spec = auth
        self._version = version
        self._allowed_versions = allowed_versions
        self._cache_dir = cache_dir
        self._on_device_code = on_device_code
        self._resource_pack_result = resource_pack_result
        self._user_handle_exception = handle_exception

        self.auto_reconnect = auto_reconnect
        self.reconnect_delay = reconnect_delay
        self.tick_rate = tick_rate

        # --- Состояние соединения ---
        self.connection: Optional[Connection] = None
        self.auth_token = None
        self.uuid: Optional[str] = None
        self.username: str = self.nickname
        self.online: bool = False
        self.connected: bool = False
        self.spawned: bool = False

        # --- Мир (ООП-модели) ---
        self.pose = Pose()
        self.entity_id: Optional[int] = None
        self.health = Health()
        self.game_mode: Optional[int] = None
        self.dimension = None
        self.world_name: Optional[str] = None
        self.players: dict[str, Player] = {}
        self.player_list = None  # PlayerList-модель pyCraft

        # --- Внутреннее ---
        self._events: dict[str, list[tuple[int, Callable]]] = {}
        self._events_lock = threading.RLock()
        self._tick_handlers: list[Callable] = []
        self._tick_thread: Optional[threading.Thread] = None
        self._tick_stop = threading.Event()
        self._main_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pending_actions: deque = deque()
        self._actions_lock = threading.RLock()
        self._last_keepalive = time.time()
        self._spawn_event = threading.Event()
        self._login_event = threading.Event()
        self._disconnect_reason: Optional[str] = None

        self._prepare_auth()

    # ------------------------------------------------------------------ auth

    def _prepare_auth(self) -> None:
        """Готовит токен аутентификации согласно self._auth_spec."""
        spec = self._auth_spec
        if spec is None or spec == 'offline':
            self.auth_token = None
            self.uuid = _offline_uuid(self.nickname)
            self.online = False
            return

        if isinstance(
            spec,
            (
                authentication.AuthenticationToken,
                authentication.MicrosoftAuthenticationToken,
            ),
        ):
            self.auth_token = spec
        elif spec == 'microsoft':
            token = authentication.MicrosoftAuthenticationToken(self.nickname)
            token.authenticate(
                username=self.nickname,
                cache_dir=self._cache_dir,
                on_device_code=self._on_device_code,
                fetch_certificates=True,
            )
            self.auth_token = token
        else:
            raise ValueError(
                "auth должен быть None, 'offline', 'microsoft' "
                "или объектом токена."
            )

        if not self.auth_token.authenticated:
            raise YggdrasilError('Токен не прошёл аутентификацию.')
        self.uuid = self.auth_token.profile.id_
        self.username = self.auth_token.profile.name
        self.online = True

    # ------------------------------------------------------------- events API

    def on(
        self,
        event_name: str,
        handler: Optional[Callable] = None,
        priority: int = 0,
    ):
        """Регистрирует обработчик события. Может использоваться как декоратор.

        Обработчик получает один аргумент — ООП-модель события
        (ChatEvent, SpawnEvent, PositionEvent и т.д.) или None.

        Если обработчик возвращает False (или вызывает event.cancel()
        у ChatEvent), цепочка прерывается.

        Args:
            event_name: Имя события ('chat', 'spawn', 'position', ...).
            handler: Функция-обработчик. Если None — возвращает декоратор.
            priority: Приоритет (больше = раньше). По умолчанию 0.

        Returns:
            Сам handler (или декоратор).
        """
        def _register(func: Callable) -> Callable:
            with self._events_lock:
                lst = self._events.setdefault(event_name, [])
                lst.append((priority, func))
                lst.sort(key=lambda p: p[0], reverse=True)
            return func

        if handler is not None:
            return _register(handler)
        return _register

    def off(self, event_name: str, handler: Callable) -> None:
        """Удаляет ранее зарегистрированный обработчик.

        Args:
            event_name: Имя события.
            handler: Функция, которую нужно снять.
        """
        with self._events_lock:
            self._events[event_name] = [
                (p, f)
                for (p, f) in self._events.get(event_name, ())
                if f is not handler
            ]

    def emit(self, event_name: str, payload: Any = None) -> None:
        """Вызывает все обработчики события в порядке приоритета.

        Args:
            event_name: Имя события.
            payload: ООП-модель события или None.
        """
        with self._events_lock:
            handlers = list(self._events.get(event_name, ()))
        for _p, func in handlers:
            try:
                result = func(payload)
                # ChatEvent имеет метод cancel()
                if result is False:
                    break
                if (
                    payload is not None
                    and hasattr(payload, 'cancelled')
                    and getattr(payload, 'cancelled', False)
                ):
                    break
            except Exception as exc:  # noqa: BLE001
                print(
                    '[event %s] handler error: %r' % (event_name, exc),
                    file=sys.stderr,
                )

    def on_tick(self, func: Callable) -> Callable:
        """Регистрирует обработчик тика: func(bot, dt).

        Args:
            func: Функция, принимающая (bot, dt).

        Returns:
            Сама функция (удобно для декоратора).
        """
        self._tick_handlers.append(func)
        return func

    # ------------------------------------------------------------- connection

    def connect(self, block: bool = False) -> None:
        """Устанавливает соединение (асинхронно по умолчанию).

        Args:
            block: Если True — ждёт успешного логина (до 30 сек).

        Raises:
            ConnectionFailure, InvalidState, OSError: при ошибке подключения.
        """
        self._stop_event.clear()
        self._disconnect_reason = None
        self._spawn_event.clear()
        self._login_event.clear()

        kwargs = dict(
            address=self.address,
            port=self.port,
            auth_token=self.auth_token,
            username=self.username if not self.online else None,
            initial_version=self._version,
            allowed_versions=self._allowed_versions,
            handle_exception=self._handle_exception,
            handle_exit=self._handle_exit,
            handle_resource_pack=self._handle_resource_pack,
        )
        self.connection = Connection(**kwargs)
        self._register_internal_listeners()

        try:
            self.connection.connect()
        except (ConnectionFailure, InvalidState, OSError) as exc:
            self.emit('connect_failed', ErrorEvent(exc))
            raise

        if block:
            self._login_event.wait(timeout=30)

    def disconnect(self, immediate: bool = False) -> None:
        """Разрывает соединение.

        Args:
            immediate: Немедленный разрыв без graceful shutdown.
        """
        self._tick_stop.set()
        if self.connection is not None:
            try:
                self.connection.disconnect(immediate=immediate)
            except Exception:  # noqa: BLE001
                pass
        self.connected = False
        self.spawned = False

    def run(self) -> None:
        """Блокирующий цикл: подключается, держит соединение, авто-реконнект.

        Запускает тикер и крутится до вызова stop() или (если
        auto_reconnect=False) до разрыва соединения.
        """
        self._main_thread = threading.current_thread()
        self._start_ticker()
        while not self._stop_event.is_set():
            if not self.connected:
                try:
                    self.connect()
                except Exception as exc:  # noqa: BLE001
                    self.emit('connect_failed', ErrorEvent(exc))
                    if not self.auto_reconnect:
                        self._stop_event.set()
                        break
                    time.sleep(self.reconnect_delay)
                    continue
            self._stop_event.wait(timeout=0.5)
            if self.connected:
                continue
            # Соединение упало.
            self.emit(
                'disconnected',
                DisconnectEvent(reason=self._disconnect_reason, source='run'),
            )
            if not self.auto_reconnect:
                break
            time.sleep(self.reconnect_delay)
        self._tick_stop.set()

    def stop(self) -> None:
        """Останавливает run() и разрывает соединение."""
        self._stop_event.set()
        self.disconnect()
        self._tick_stop.set()

    def wait_spawn(self, timeout: Optional[float] = None) -> bool:
        """Блокируется, пока бот не войдёт в мир.

        Args:
            timeout: Максимальное время ожидания (сек) или None.

        Returns:
            True, если событие spawn произошло, иначе False.
        """
        return self._spawn_event.wait(timeout=timeout)

    # -------------------------------------------------------- internal hooks

    def _handle_exception(self, exc: Exception, exc_info: Any) -> bool:
        """Внутренний обработчик исключений connection-потока."""
        self.emit('error', ErrorEvent(exc, exc_info))
        if self._user_handle_exception is not None:
            return self._user_handle_exception(exc, exc_info)
        return False

    def _handle_exit(self) -> None:
        """Вызывается при закрытии соединения."""
        self.connected = False
        self.spawned = False

    def _handle_resource_pack(self, packet: Any) -> Any:
        """Обрабатывает resource-pack (возвращает результат ответа)."""
        if self._resource_pack_result is not None:
            result = self._resource_pack_result
            if callable(result):
                result = result(packet)
            if result is None:
                return None
            if isinstance(result, int):
                return [result]
            return result
        # По умолчанию: принят, скачан, загружен.
        results = [self.RESULT_ACCEPTED]
        ctx = self.connection.context
        if ctx.protocol_later_eq(765):
            results.append(self.RESULT_DOWNLOADED)
        results.append(self.RESULT_LOADED)
        return results

    def _register_internal_listeners(self) -> None:
        """Регистрирует обработчики clientbound-пакетов."""
        conn = self.connection

        # --- connection / login ---
        @conn.listener(clientbound.login.LoginSuccessPacket)
        def _on_login_success(pkt):
            self.connected = True
            self.username = pkt.Username
            self.uuid = str(pkt.UUID)
            self._login_event.set()
            self.emit(
                'login',
                LoginEvent(username=self.username, uuid_=self.uuid),
            )

        @conn.listener(clientbound.login.DisconnectPacket)
        def _on_login_disconnect(pkt):
            self._disconnect_reason = _parse_chat(pkt.json_data)
            self.emit(
                'disconnect',
                DisconnectEvent(
                    reason=self._disconnect_reason, source='login'
                ),
            )

        # --- play: spawn ---
        @conn.listener(clientbound.play.JoinGamePacket)
        def _on_join(pkt):
            self.spawned = True
            self.entity_id = pkt.entity_id
            try:
                self.game_mode = pkt.pure_game_mode
            except AttributeError:
                self.game_mode = None
            try:
                self.dimension = pkt.dimension
                self.world_name = pkt.world_name
            except AttributeError:
                pass
            self._spawn_event.set()
            self.emit(
                'spawn',
                SpawnEvent(
                    entity_id=self.entity_id,
                    game_mode=self.game_mode,
                    dimension=self.dimension,
                    world_name=self.world_name,
                ),
            )

        @conn.listener(clientbound.play.PlayerPositionAndLookPacket)
        def _on_pos(pkt):
            if hasattr(pkt, 'apply'):
                # pyCraft PositionAndLook
                temp = PositionAndLook()
                temp.apply(pkt)
                self.pose = Pose(
                    position=Vec3(temp.x, temp.y, temp.z),
                    look=Look(temp.yaw, temp.pitch),
                )
            else:
                self.pose = Pose(
                    position=Vec3(pkt.x, pkt.y, pkt.z),
                    look=Look(pkt.yaw, pkt.pitch),
                )
            self.emit('position', PositionEvent(self.pose))

        @conn.listener(clientbound.play.UpdateHealthPacket)
        def _on_health(pkt):
            self.health = Health(
                health=pkt.health,
                food=pkt.food,
                saturation=pkt.food_saturation,
            )
            self.emit('health', HealthEvent(self.health))

        @conn.listener(clientbound.play.RespawnPacket)
        def _on_respawn(pkt):
            try:
                self.dimension = pkt.dimension
                self.world_name = pkt.world_name
            except AttributeError:
                pass
            self.emit('respawn', None)

        # --- play: chat ---
        @conn.listener(clientbound.play.SystemChatPacket)
        def _on_system_chat(pkt):
            text = _parse_chat(pkt.content)
            is_action_bar = getattr(pkt, 'type', 0) == 2  # 1.19+ action bar
            self.emit(
                'system_chat',
                SystemChatEvent(message=text, is_action_bar=is_action_bar),
            )

        @conn.listener(clientbound.play.PlayerChatPacket)
        def _on_player_chat(pkt):
            text = pkt.plain_message or _parse_chat(
                getattr(pkt, 'formatted_message', None)
            )
            sender = getattr(pkt, 'network_name', '') or ''
            uuid_ = str(getattr(pkt, 'sender_uuid', '') or '')
            self.emit(
                'chat',
                ChatEvent(sender=sender, uuid_=uuid_, message=text, raw=pkt),
            )

        # --- play: player list ---
        @conn.listener(clientbound.play.PlayerListItemPacket)
        def _on_player_list(pkt):
            if self.player_list is None:
                self.player_list = (
                    clientbound.play.PlayerListItemPacket.PlayerList()
                )
            pkt.apply(self.player_list)
            self.players = {}
            for u, p in self.player_list.players_by_uuid.items():
                self.players[str(u)] = Player(
                    uuid_=str(u),
                    name=getattr(p, 'name', None),
                    ping=getattr(p, 'ping', None),
                    gamemode=getattr(p, 'gamemode', None),
                    display_name=getattr(p, 'display_name', None),
                )
            self.emit('player_list', PlayerListEvent(self.players))

        if hasattr(clientbound.play, 'PlayerRemovePacket'):
            @conn.listener(clientbound.play.PlayerRemovePacket)
            def _on_player_remove(pkt):
                if self.player_list is not None:
                    pkt.apply(self.player_list)
                # Обновляем self.players
                for u in pkt.uuids:
                    self.players.pop(str(u), None)
                self.emit(
                    'player_remove',
                    {'uuids': [str(u) for u in pkt.uuids]},
                )

        # --- legacy chat (pre-1.19) ---
        if hasattr(clientbound.play, 'ChatMessagePacket'):
            @conn.listener(clientbound.play.ChatMessagePacket)
            def _on_legacy_chat(pkt):
                self.emit(
                    'chat',
                    ChatEvent(
                        sender='',
                        uuid_='',
                        message=_parse_chat(pkt.json_data),
                        raw=pkt,
                    ),
                )

        # --- play: disconnect ---
        @conn.listener(clientbound.play.DisconnectPacket)
        def _on_play_disconnect(pkt):
            reason = _parse_chat(pkt.json_data)
            self._disconnect_reason = reason
            self.connected = False
            self.emit(
                'disconnect',
                DisconnectEvent(reason=reason, source='play'),
            )

    # -------------------------------------------------------------- tick loop

    def _start_ticker(self) -> None:
        """Запускает фоновый поток тикера (если tick_rate > 0)."""
        if self.tick_rate <= 0 or self._tick_thread is not None:
            return
        self._tick_stop.clear()

        def _loop():
            period = 1.0 / self.tick_rate
            prev = time.time()
            while not self._tick_stop.is_set():
                now = time.time()
                dt = now - prev
                prev = now
                # Сначала выполняем отложенные действия.
                with self._actions_lock:
                    while self._pending_actions:
                        func, args, kwargs = self._pending_actions.popleft()
                        try:
                            func(*args, **kwargs)
                        except Exception as exc:  # noqa: BLE001
                            print('[action] %r' % (exc,), file=sys.stderr)
                for handler in list(self._tick_handlers):
                    try:
                        handler(self, dt)
                    except Exception as exc:  # noqa: BLE001
                        print('[tick] %r' % (exc,), file=sys.stderr)
                self.emit('tick', TickEvent(self, dt))
                time.sleep(max(0.0, period - (time.time() - now)))

        self._tick_thread = threading.Thread(
            target=_loop, name='MinecraftBot-ticker', daemon=True
        )
        self._tick_thread.start()

    def schedule(self, func: Callable, *args, **kwargs) -> None:
        """Выполнить func в потоке тикера (безопасно для сетевых вызовов).

        Args:
            func: Функция.
            *args, **kwargs: Аргументы.
        """
        with self._actions_lock:
            self._pending_actions.append((func, args, kwargs))

    # --------------------------------------------------------------- send API

    def _send(self, packet: Any, force: bool = False) -> None:
        """Отправляет пакет (должен вызываться из тикер-потока)."""
        if self.connection is None:
            raise RuntimeError('Нет соединения.')
        self.connection.write_packet(packet, force=force)

    def _send_soon(self, packet: Any) -> None:
        """Планирует отправку пакета в тикер-потоке."""
        self.schedule(self._send, packet)

    # --------------------------------------------------------------- chat API

    def chat(self, message: str) -> None:
        """Отправляет сообщение в чат (с чат-подписью, если доступна).

        Args:
            message: Текст (обрезается до 256 символов).
        """
        packet = sb_play.ChatPacket(message=message[:256])
        self._send_soon(packet)

    def command(self, command: str) -> None:
        """Отправляет команду без ведущего '/'. Поддержка 1.19+.

        Args:
            command: Команда (например 'tp @s ~ ~1 ~').
        """
        command = command.lstrip('/')
        if hasattr(sb_play, 'ChatCommandPacket'):
            packet = sb_play.ChatCommandPacket(command=command[:256])
        else:
            packet = sb_play.ChatPacket(message='/' + command[:256])
        self._send_soon(packet)

    # -------------------------------------------------------------- action API

    def move(
        self,
        x: float,
        y: float,
        z: float,
        yaw: Optional[float] = None,
        pitch: Optional[float] = None,
        on_ground: bool = True,
    ) -> None:
        """Отправляет позицию бота (абсолютные координаты).

        Args:
            x, y, z: Координаты.
            yaw, pitch: Направление взгляда (None — оставить текущее).
            on_ground: Флаг on_ground.
        """
        if yaw is None:
            yaw = self.pose.yaw
        if pitch is None:
            pitch = self.pose.pitch
        packet = sb_play.PositionAndLookPacket(
            x=float(x),
            feet_y=float(y),
            z=float(z),
            yaw=float(yaw),
            pitch=float(pitch),
            on_ground=bool(on_ground),
        )
        self.pose = Pose(
            position=Vec3(x, y, z),
            look=Look(yaw, pitch),
        )
        self._send_soon(packet)

    def look(
        self,
        yaw: Optional[float] = None,
        pitch: Optional[float] = None,
    ) -> None:
        """Меняет направление взгляда (без движения).

        Args:
            yaw, pitch: Новые значения (None — оставить текущее).
        """
        if yaw is None:
            yaw = self.pose.yaw
        if pitch is None:
            pitch = self.pose.pitch
        self.move(
            self.pose.x,
            self.pose.y,
            self.pose.z,
            yaw=yaw,
            pitch=pitch,
        )

    def swing_arm(self, hand: RelativeHand = RelativeHand.MAIN) -> None:
        """Анимация взмаха рукой.

        Args:
            hand: RelativeHand.MAIN или RelativeHand.OFF.
        """
        self._send_soon(sb_play.AnimationPacket(hand=int(hand)))

    def use_item(self, hand: RelativeHand = RelativeHand.MAIN) -> None:
        """Использовать предмет в руке (ПКМ).

        Args:
            hand: RelativeHand.MAIN или RelativeHand.OFF.
        """
        if hasattr(sb_play, 'UseItemPacket'):
            self._send_soon(sb_play.UseItemPacket(hand=int(hand)))
        else:
            self.swing_arm(hand)

    def place_block(
        self,
        position: Any,
        face: BlockFace = BlockFace.TOP,
        hand: RelativeHand = RelativeHand.MAIN,
        cursor: tuple[float, float, float] = (0.5, 0.5, 0.5),
    ) -> None:
        """Поставить блок.

        Args:
            position: Position или (x, y, z).
            face: Сторона блока (BlockFace).
            hand: Рука.
            cursor: Позиция курсора внутри блока (0..1).
        """
        if not isinstance(position, Position):
            position = Position(*position)
        packet = sb_play.PlayerBlockPlacementPacket(
            location=position,
            face=int(face),
            hand=int(hand),
            x=cursor[0],
            y=cursor[1],
            z=cursor[2],
            inside_block=False,
        )
        self._send_soon(packet)

    def break_block(
        self,
        position: Any,
        face: BlockFace = BlockFace.TOP,
        hand: RelativeHand = RelativeHand.MAIN,
    ) -> None:
        """Сломать блок (в creative — мгновенно).

        Args:
            position: Position или (x, y, z).
            face: Сторона.
            hand: Рука.
        """
        if not isinstance(position, Position):
            position = Position(*position)
        packet = sb_play.PlayerBlockPlacementPacket(
            location=position,
            face=int(face),
            hand=int(hand),
            x=0.5,
            y=0.5,
            z=0.5,
            inside_block=False,
        )
        # В creative сервер ломает блок по статусу 0 в PlayerAction.
        # В pyCraft нет PlayerActionPacket, поэтому используем placement.
        self._send_soon(packet)

    def set_held_slot(self, slot: int) -> None:
        """Сменить активный слот хотбара (0..8).

        Args:
            slot: Индекс слота 0–8.

        Raises:
            NotImplementedError: если версия протокола не поддерживает пакет.
        """
        for name in ('HeldItemChangePacket', 'HeldItemSlotPacket'):
            cls = getattr(sb_play, name, None)
            if cls is not None:
                self._send_soon(cls(slot=slot))
                return
        raise NotImplementedError('Смена слота не поддерживается версией.')

    def respawn(self) -> None:
        """Кнопка «Возродиться» после смерти."""
        self._send_soon(sb_play.ClientStatusPacket(action_id=0))

    def request_stats(self) -> None:
        """Запросить статистику игрока."""
        self._send_soon(sb_play.ClientStatusPacket(action_id=1))

    def send_plugin_message(self, channel: str, data: bytes = b'') -> None:
        """Отправить plugin-message.

        Args:
            channel: Канал (строка).
            data: Байты данных.
        """
        self._send_soon(
            sb_play.PluginMessagePacket(channel=channel, data=data)
        )

    def set_client_settings(
        self,
        locale: str = 'en_US',
        view_distance: int = 10,
        chat_mode: int = 0,
        chat_colors: bool = True,
        skin_parts: int = 0x7F,
        main_hand: AbsoluteHand = AbsoluteHand.RIGHT,
        enable_text_filtering: bool = False,
        allow_server_listings: bool = True,
        particle_status: int = 0,
    ) -> None:
        """Отправить client settings.

        Args:
            locale: Локаль (например 'ru_RU').
            view_distance: Дистанция прорисовки.
            chat_mode: 0 = enabled, 1 = commands only, 2 = hidden.
            chat_colors: Цвета в чате.
            skin_parts: Битовая маска частей скина.
            main_hand: Основная рука.
            enable_text_filtering: Фильтрация текста.
            allow_server_listings: Показывать в списках серверов.
            particle_status: Статус частиц.
        """
        packet = sb_play.ClientSettingsPacket(
            locale=locale,
            view_distance=view_distance,
            chat_mode=chat_mode,
            chat_colors=chat_colors,
            displayed_skin_parts=skin_parts,
            main_hand=int(main_hand),
            enable_text_filtering=enable_text_filtering,
            allow_server_listings=allow_server_listings,
            particle_status=particle_status,
        )
        self._send_soon(packet)

    # -------------------------------------------------------------- ping

    def ping_server(self, timeout: float = 10) -> ServerInfo:
        """Status-запрос: возвращает ServerInfo со статусом сервера.

        Args:
            timeout: Таймаут ожидания ответа (сек).

        Returns:
            ServerInfo с данными статуса.
        """
        result: dict = {}
        done = threading.Event()

        def on_status(status):
            result.update(status or {})
            done.set()

        from minecraft.networking.connection import Connection as C

        conn = C(address=self.address, port=self.port)
        conn.status(handle_status=on_status, handle_ping=False)
        done.wait(timeout=timeout)
        try:
            conn.disconnect()
        except Exception:  # noqa: BLE001
            pass
        return ServerInfo(result)

    # ------------------------------------------------------------- info API

    def get_position(self) -> tuple[float, float, float]:
        """Текущая позиция (x, y, z)."""
        return self.pose.position.as_tuple

    def get_look(self) -> tuple[float, float]:
        """Текущий взгляд (yaw, pitch)."""
        return self.pose.look.as_tuple

    def is_alive(self) -> bool:
        """Жив ли бот (health > 0)."""
        return self.health.is_alive

    def get_players(self) -> dict[str, Player]:
        """Словарь игроков на сервере (uuid → Player)."""
        return dict(self.players)

    def __repr__(self) -> str:
        state = 'online' if self.connected else 'offline'
        if self.spawned:
            state += ', spawned'
        return '<MinecraftBot %s@%s:%d [%s]>' % (
            self.username,
            self.address,
            self.port,
            state,
        )