"""Dataclasses of florestbotfunctions."""
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os, re
import random, requests
import aiohttp
import asyncio
import zipfile
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as Service1
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from tqdm.asyncio import tqdm
import numpy
import cv2
from yoloface import face_analysis
from telethon.sync import TelegramClient
from mcstatus import JavaServer, BedrockServer
from g4f.client import Client, AsyncClient
from g4f.Provider import OIVSCodeSer2, Blackbox, Chatai, LegacyLMArena, PollinationsAI, RetryProvider, ARTA, PollinationsImage
from g4f.Provider import Together
from yt_dlp import YoutubeDL
import torch
from whisper import load_model
from moviepy import VideoFileClip, TextClip, CompositeVideoClip
import librosa
from typing import Dict, Any, Optional, List
import xml.etree.ElementTree as ET
import feedparser
from newspaper import Article
import datetime
from donationalerts.asyncio_api import Alert, Event
from functools import wraps

from dataclasses import dataclass
from typing import Any, Dict, Callable
from duckduckgo_search import DDGS
from bs4 import BeautifulSoup
from PIL import Image
import io

class SearchResultImage:
    def __init__(self, title: str, image: str, thumbnail: str, url: str,
                 height: int, width: int, source: str):
        self._title = title
        self._image = image
        self._thumbnail = thumbnail
        self._url = url
        self._height = height
        self._width = width
        self._source = source

    @property
    def title(self) -> str:
        return self._title

    @property
    def image(self) -> str:
        return self._image

    @property
    def thumbnail(self) -> str:
        return self._thumbnail

    @property
    def url(self) -> str:
        return self._url

    @property
    def height(self) -> int:
        return self._height

    @property
    def width(self) -> int:
        return self._width

    @property
    def source(self) -> str:
        return self._source

    @property
    def aspect_ratio(self) -> float:
        """Вычисляет соотношение сторон изображения"""
        return self._width / self._height if self._height else 0

    def __repr__(self):
        return f"SearchResultImage(title={self._title!r}, url={self._url!r})"

class SearchResult:
    def __init__(self, data: dict):
        self.data = data
    @property
    def title(self):
        """Название сайта из выдачи."""
        return self.data.get('title')
    @property
    def body(self):
        """Описание сайта."""
        return self.data.get('body')
    @property
    def href(self):
        """Ссылка на сайт."""
        return self.data.get('href')
    def __str__(self):
        return f'Название: {self.title}\nОписание: {self.body}\nСсылка на сайт: {self.href}'

class Donate:
    """
    Класс-обёртка над словарём события DonationAlerts.
    Позволяет получать данные события через свойства (property).
    """

    def __init__(self, data: Dict[str, Any]):
        if not isinstance(data, dict):
            raise TypeError("Donate data must be a dict")
        self._data = data

    # ---- Основные свойства ---- #

    @property
    def id(self) -> int:
        """Уникальный ID доната."""
        return int(self._data.get("id", 0))

    @property
    def alert_type(self) -> str:
        """Тип алерта (donation, subscription, etc)."""
        return self._data.get("alert_type", "")

    @property
    def is_shown(self) -> str:
        """Показывать ли оповещение на экране."""
        return self._data.get("is_shown", "")

    @property
    def additional_data(self) -> dict:
        """Дополнительная информация о донате."""
        return self._data.get("additional_data", {})

    @property
    def billing_system(self) -> str:
        """Название платёжной системы."""
        return self._data.get("billing_system", "")

    @property
    def billing_system_type(self) -> str:
        """Тип платёжной системы."""
        return self._data.get("billing_system_type", "")

    @property
    def username(self) -> str:
        """Имя донатера."""
        return self._data.get("username", "")

    @property
    def amount(self) -> float:
        """Сумма доната (как float)."""
        try:
            return float(self._data.get("amount", 0))
        except ValueError:
            return 0.0

    @property
    def amount_str(self) -> str:
        """Сумма как строка."""
        return self._data.get("amount", "0")

    @property
    def amount_formatted(self) -> str:
        """Красиво форматированная сумма (например: 100 ₽)."""
        return self._data.get("amount_formatted", "")

    @property
    def amount_main(self) -> int:
        """Округлённая сумма (целое число)."""
        return int(self._data.get("amount_main", 0))

    @property
    def currency(self) -> str:
        """Валюта доната (RUB, USD, EUR...)."""
        return self._data.get("currency", "")

    @property
    def message(self) -> str:
        """Сообщение донатера."""
        return self._data.get("message", "")

    @property
    def header(self) -> str:
        """Заголовок доната."""
        return self._data.get("header", "")

    @property
    def date_created(self) -> Any:
        """Дата создания доната."""
        return self._data.get("date_created")

    @property
    def emotes(self) -> str:
        """Эмодзи, прикреплённые к сообщению."""
        return self._data.get("emotes", "")

    @property
    def ap_id(self) -> str:
        """Application ID."""
        return self._data.get("ap_id", "")

    @property
    def is_test_alert(self) -> bool:
        """Проверочный ли это донат."""
        return bool(self._data.get("_is_test_alert", False))

    @property
    def message_type(self) -> str:
        """Тип сообщения (text, tts?)."""
        return self._data.get("message_type", "")

    @property
    def preset_id(self) -> int:
        """ID пресета алерта."""
        return int(self._data.get("preset_id", 0))

    @property
    def objects(self) -> dict:
        """Вложенные объекты DonationAlerts."""
        return self._data.get("objects", {})

    # ---- Утилиты ---- #

    def to_dict(self) -> Dict[str, Any]:
        """Получить исходный словарь полностью."""
        return self._data
    
class Voter:
    def __init__(self, _data: dict):
        self._data = _data
    @property
    def username(self):
        """Ник голосующего."""
        return self._data.get('username')
    @property
    def votes(self):
        """Количество голосов."""
        return self._data.get('votes')

class HotMCServer:

    def __init__(self, data: dict, url: str):
        self._data = data or {}
        self.url = url or 'none'

    # ----------------------- Базовая информация -----------------------

    @property
    def title(self):
        return self._data.get("title")

    @property
    def description(self):
        return self._data.get("description")

    @property
    def ip(self):
        return self._data.get("ip")

    @property
    def bedrock_ip(self):
        return self._data.get("bedrock_ip")

    @property
    def versions(self):
        return self._data.get("versions", [])

    @property
    def status(self):
        return self._data.get("status")

    @property
    def players_online(self):
        return self._data.get("players_online")

    @property
    def rating_position(self):
        return self._data.get("rating_position")

    @property
    def votes(self):
        return self._data.get("votes")

    @property
    def site(self):
        return self._data.get("site")

    # ----------------------- Uptime / графики -----------------------

    @property
    def uptime_text(self):
        return self._data.get("uptime_text")

    @property
    def uptime_dataset(self):
        return self._data.get("uptime_dataset")

    @property
    def players_time_series(self):
        return self._data.get("players_time_series", [])

    # ----------------------- Мобы -----------------------

    @property
    def mobs(self):
        """Возвращает список мобов: [{'name':..., 'count':...}, ...]"""
        return self._data.get("mobs", [])

    # ----------------------- Теги -----------------------

    @property
    def tags(self):
        """Возвращает словарь: { 'Особенности': [...], ... }"""
        return self._data.get("tags", {})

    # ----------------------- Ссылки / изображения -----------------------

    @property
    def links(self):
        return self._data.get("links", [])

    @property
    def images(self):
        return self._data.get("images", [])

    # ----------------------- Удобные методы форматирования -----------------------

    @property
    def mobs_text(self):
        if not self.mobs:
            return "Нет данных"
        return "\n".join(f"• {m.get('name')} × {m.get('count')}" for m in self.mobs)

    @property
    def tags_text(self):
        if not self.tags:
            return "Нет тегов"
        txt = []
        for group, items in self.tags.items():
            txt.append(f"<b>{group}:</b> {', '.join(items)}")
        return "\n".join(txt)

    @property
    def players_graph_info(self):
        if not self.players_time_series:
            return "Нет данных"
        return f"{len(self.players_time_series)} точек графика"
    
    def get_voters(self):
        """Дает подробный список тех, кто голосовал за сервер."""
        m = re.search(r"-(\d+)$", self.url)
        if m:
            id__ = m.group(1)
        else:
            id__ = None

        votes_list = []

        if id__:
            headers2 = {"User-Agent":"Mozilla/5.0"}
            start_html = requests.get(
                f'https://hotmc.ru/vote-{id__}',
                headers=headers2
            ).text

            soup = BeautifulSoup(start_html, "html.parser")
            table = soup.find("table", class_="table table-hover table-condensed table-striped")

            if table:
                tbody = table.find("tbody")
                if tbody:
                    rows = tbody.find_all("tr")
                    for row in rows:
                        cols = row.find_all("td")
                        if len(cols) >= 2:
                            nick = cols[0].text.strip()
                            count = int(cols[1].text.strip())
                            votes_list.append((nick, count))
            return [Voter({"username":i[0], "votes":i[1]}) for i in votes_list]

    # ----------------------- Готовый форматированный вывод -----------------------

    def format(self) -> str:
        return f"""
<b>{self.title}</b>

{self.description}

<b>Адрес:</b>
• Java: <code>{self.ip}</code>
• Bedrock: <code>{self.bedrock_ip}</code>

<b>Версии:</b> {", ".join(self.versions)}

<b>Статус:</b> {self.status}
<b>Онлайн:</b> {self.players_online}
<b>Рейтинг HotMC:</b> {self.rating_position}
<b>Голоса:</b> {self.votes}

<b>Сайт:</b> {self.site}

<b>Uptime:</b> {self.uptime_text}

<b>График онлайна:</b>
{self.players_graph_info}

<b>Коллекция мобов:</b>
{self.mobs_text}

<b>Теги:</b>
{self.tags_text}
""".strip()
    def __str__(self):
        return self.format()

class ArticleInfo:
    def __init__(self, data: dict):
        self.data = data
    @property
    def title(self):
        """Заголовок статьи."""
        return self.data.get('title')
    @property
    def text(self):
        """Содержание статьи."""
        return self.data.get('text')
    @property
    def top_image(self):
        """Главное изображение на странице (ссылка)."""
        return self.data.get('top_image')
    def download_top_image(self):
        """Скачивает изображение и возвращает в bytes."""
        try:
            r = requests.get(self.top_image, headers={"User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:15.0) Gecko/20100101 Firefox/15.0.1"})
            if r.status_code != 200:
                return
            else:
                return r.content
        except:
            return

class MinecraftServer:
    """Информация о Minecraft-сервере."""

    def __init__(self, data: dict):
        self._data = data  # защищённый атрибут

    # ====== Свойства ======

    @property
    def online(self) -> bool:
        return self._data.get("online", False)

    @property
    def ip(self) -> str:
        return self._data.get("ip", "—")

    @property
    def motd(self) -> str:
        motd_data = self._data.get("motd", {}).get("clean", [])
        return "\n".join(motd_data) if motd_data else "—"

    @property
    def version(self) -> str:
        return self._data.get("version", "—")

    @property
    def software(self) -> str:
        return self._data.get("software", "—")

    @property
    def map(self) -> str:
        return self._data.get("map", "—")

    @property
    def players_online(self) -> int:
        return self._data.get("players", {}).get("online", 0)

    @property
    def players_max(self) -> int:
        return self._data.get("players", {}).get("max", 0)

    @property
    def players_list(self) -> list[str]:
        return self._data.get("players", {}).get("list", [])

    @property
    def icon(self) -> str | None:
        return self._data.get("icon")
    
    def hotmc_search(self, debug: bool = False, proxies: dict[str, str] = {}):
        """Данная функция ищет информацию по серверу, к которому относится данный объект.\nВозвращает url на страницу сервера на мониторинге, или None.\ndebug: делать исключения, если не получилось из-за сетевой ошибки.\nproxies: прокси, которые вы можете использовать.\nФункция может работать медленно из-за подбора каптчи через нейросеть."""
        client_for_gpt = Client()
        def get(image: bytes):
            r = client_for_gpt.chat.completions.create([{"role":"user", 'content':'Напиши цифры, которые изображены на фотографии. Более ничего.'}], 'gpt-4o-mini', RetryProvider([PollinationsAI, Chatai, OIVSCodeSer2, Blackbox, LegacyLMArena, PollinationsAI]), max_tokens=4096, web_search=True, image=image, proxy=proxies.get('http')).choices[0].message.content
            while True:
                if r != 'Login to continue':
                    return r
                else:
                    _ = client_for_gpt.chat.completions.create([{"role":"user", 'content':'Напиши цифры, которые изображены на фотографии. Более ничего.'}], 'gpt-4o-mini', RetryProvider([PollinationsAI, Chatai, OIVSCodeSer2, Blackbox, LegacyLMArena, PollinationsAI]), max_tokens=4096, web_search=True, image=image, proxy=proxies.get('http')).choices[0].message.content
                    if _ != 'Login to continue':
                        return _
                    else:
                        continue

        def parse_hotmc_html(html: str):
            soup = BeautifulSoup(html, "html.parser")

            # Проверяем, нет ли сообщения "не найдены"
            not_found_block = soup.find("div", class_="servers-not-found")
            if not_found_block:
                return {
                    "results": [],
                    "count": 0,
                    "not_found": True
                }

            table = soup.find("div", class_="table_servers")
            if not table:
                return {
                    "results": [],
                    "count": 0,
                    "not_found": True
                }

            rows = table.find_all("tr")
            results = []

            for row in rows:
                # пропускаем заголовок таблицы
                if row.find("th"):
                    continue

                tds = row.find_all("td")
                if len(tds) < 6:
                    continue

                # --- Position ---
                try:
                    position = int(tds[0].get_text(strip=True))
                except:
                    position = None

                # --- Server name + URL ---
                name_block = tds[1].find("div", class_="s_name")
                if name_block and name_block.a:
                    name = name_block.a.get_text(strip=True)
                    url = "https://hotmc.ru" + name_block.a["href"]
                else:
                    name, url = None, None

                # --- Flag (country code) ---
                flag_img = tds[1].find("img", class_="flag")
                if flag_img:
                    country = flag_img["class"][1].replace("flag-", "")
                else:
                    country = None

                # --- Description ---
                desc_block = tds[1].find("div", class_="s_description")
                description = desc_block.get_text(strip=True) if desc_block else None

                # --- Preview image ---
                img_block = tds[2].find("img")
                image = img_block["src"] if img_block else None

                # --- Versions ---
                version_block = tds[3]

                java_version = None
                pe_version = None

                spans = version_block.find_all("span")
                if len(spans) >= 1:
                    java_version = spans[0].get_text(strip=True)
                if len(spans) >= 2:
                    # иногда вторая строка — PE
                    text = spans[1].get_text(strip=True)
                    if "ПЕ" in text or "PE" in text:
                        pe_version = text

                # --- Players ---
                players_block = tds[4]
                online_span = players_block.find("span", class_="players-online")
                max_span = players_block.find("span", class_="players-all")

                try:
                    online = int(online_span.get_text(strip=True)) if online_span else None
                except:
                    online = None

                try:
                    max_players = int(max_span.get_text(strip=True).replace("из", "").strip()) if max_span else None
                except:
                    max_players = None

                # --- Diamonds ---
                diamonds_td = tds[5].find("span", class_="s_quantity")
                try:
                    diamonds = int(diamonds_td.get_text(strip=True)) if diamonds_td else 0
                except:
                    diamonds = 0

                results.append({
                    "position": position,
                    "name": name,
                    "url": url,
                    "country": country,
                    "description": description,
                    "image": image,
                    "version_java": java_version,
                    "version_pe": pe_version,
                    "players_online": online,
                    "players_max": max_players,
                    "diamonds": diamonds
                })

            return {
                "results": results,
                "count": len(results),
                "not_found": len(results) == 0
            }

        session = requests.Session()

        # 1. Загружаем страницу, чтобы получить CSRF токен
        page = session.get("https://hotmc.ru/najti-server-minecraft",
                        headers={"User-Agent": "Mozilla/5.0"},
                        proxies=proxies)
        if page.status_code != 200:
            if debug:
                raise Exception(f'Все плохо! Попробуйте позже.')
            return
        soup = BeautifulSoup(page.text, "html.parser")

        # 2. Достаём CSRF токен
        csrf = soup.find("input", {"name": "_csrf"})
        if not csrf:
            print("Не удалось найти CSRF токен")
            return None
        csrf_value = csrf["value"]

        # 3. Скачиваем картинку капчи
        captcha_url = "https://hotmc.ru/captcha/render/captcha"
        captcha_img = session.get(captcha_url, headers={"User-Agent": "Mozilla/5.0"}, proxies=proxies)

        if captcha_img.status_code != 200:
            if debug:
                raise Exception(f'ой-ой.')
            else:
                return

        result = get(captcha_img.content)

        captcha_solution = result

        # 4. Формируем POST запрос
        data = {
            "_csrf": csrf_value,
            "ServerAddressCollector[address]": self.ip,
            "CaptchaCollector[captcha]": captcha_solution
        }

        response = session.post(
            "https://hotmc.ru/najti-server-minecraft",
            data=data,
            headers={"User-Agent": "Mozilla/5.0"},
            proxies=proxies
        )

        if response.status_code != 200:
            if debug:
                raise Exception()
            else:
                return

        parsed = parse_hotmc_html(response.text)
        if parsed.get('not_found'):
            return
        else:
            list_ = parsed.get('results', [{}])
            return str(list_[0].get('url'))

    # ====== Строковое представление ======

    def __str__(self):
        status = "🟢 Онлайн" if self.online else "🔴 Оффлайн"
        return (
            f"{status} — {self.ip}\n"
            f"Версия: {self.version}\n"
            f"Игроки: {self.players_online}/{self.players_max}\n"
            f"MOTD: {self.motd}"
        )


class News:
    def __init__(self, data: dict[str, str]):
        self._data = data  # защищённый атрибут

    # Название новости
    @property
    def title(self) -> str:
        return self._data.get("title", "—")

    # Ссылка на новость
    @property
    def link(self) -> str:
        return self._data.get("link", "—")

    # Дата публикации
    @property
    def published(self) -> str:
        return self._data.get("published", "—")

    # Краткое описание
    @property
    def description(self) -> str:
        return self._data.get("description", "—")

    # Строковое представление для печати
    def __str__(self):
        return f"{self.title} - {self.published}\n{self.link}"

class SteamUser:
    """
    Класс для представления пользователя Steam на основе данных JSON, полученных, например, из Steam API.
    
    Attributes
    ----------
    data : dict
        Исходные данные пользователя Steam в формате словаря.
    """

    def __init__(self, data: dict):
        """
        Инициализация объекта SteamUser.

        Parameters
        ----------
        data : dict
            Словарь с информацией о пользователе Steam.
        """
        self.data = data

    @property
    def steam_id64(self) -> str:
        """64-битный SteamID пользователя."""
        return self.data.get('steamID64')

    @property
    def steam_id(self) -> str:
        """Псевдоним пользователя (логин в Steam)."""
        return self.data.get('steamID')

    @property
    def online_state(self) -> str:
        """Текущее состояние пользователя (online, offline, in-game и т.д.)."""
        return self.data.get('onlineState')

    @property
    def state_message(self) -> str:
        """Сообщение, связанное с состоянием пользователя (например, 'Offline', 'In-Game')."""
        return self.data.get('stateMessage')

    @property
    def privacy_state(self) -> str:
        """Статус приватности профиля (public, private и т.п.)."""
        return self.data.get('privacyState')

    @property
    def visibility_state(self) -> int:
        """Цифровое значение уровня видимости профиля."""
        val = self.data.get('visibilityState')
        return int(val) if val is not None and val.isdigit() else None

    @property
    def avatar_icon(self) -> str:
        """URL иконки аватара (малый размер)."""
        return self.data.get('avatarIcon')

    @property
    def avatar_medium(self) -> str:
        """URL среднего размера аватара."""
        return self.data.get('avatarMedium')

    @property
    def avatar_full(self) -> str:
        """URL аватара полного размера."""
        return self.data.get('avatarFull')

    @property
    def vac_banned(self) -> bool:
        """True, если пользователь VAC-забанен."""
        return self.data.get('vacBanned') == '1'

    @property
    def trade_ban_state(self) -> str:
        """Состояние торгового бана (например, 'None', 'Probation' и т.д.)."""
        return self.data.get('tradeBanState')

    @property
    def is_limited_account(self) -> bool:
        """True, если аккаунт ограничен (например, из-за отсутствия покупок)."""
        return self.data.get('isLimitedAccount') == '1'

    @property
    def custom_url(self) -> str:
        """Пользовательский URL профиля (steamcommunity.com/id/...)."""
        return self.data.get('customURL')

    @property
    def member_since(self) -> str:
        """Дата регистрации пользователя в Steam."""
        return self.data.get('memberSince')

    @property
    def steam_rating(self) -> float | None:
        """Рейтинг Steam пользователя (может отсутствовать)."""
        val = self.data.get('steamRating')
        try:
            return float(val) if val is not None else None
        except ValueError:
            return None

    @property
    def hours_played_2wk(self) -> float:
        """Количество часов, сыгранных за последние 2 недели."""
        val = self.data.get('hoursPlayed2Wk')
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    @property
    def headline(self) -> str:
        """Краткий заголовок профиля (может быть None)."""
        return self.data.get('headline')

    @property
    def location(self) -> str:
        """Местоположение пользователя."""
        return self.data.get('location')

    @property
    def realname(self) -> str:
        """Настоящее имя пользователя."""
        return self.data.get('realname')

    @property
    def summary(self) -> str:
        """Описание профиля пользователя (HTML-теги <br> заменяются на перенос строки)."""
        summary = self.data.get('summary', '')
        return summary.replace('<br>', '\n') if summary else ''

    def __str__(self) -> str:
        """
        Возвращает краткое текстовое представление пользователя.
        """
        return (
            f"SteamUser({self.steam_id})\n"
            f"Имя: {self.realname}\n"
            f"Статус: {self.online_state} ({self.state_message})\n"
            f"Профиль: https://steamcommunity.com/id/{self.custom_url}\n"
            f"Регистрация: {self.member_since}\n"
            f"Местоположение: {self.location}\n"
            f"VAC бан: {'Да' if self.vac_banned else 'Нет'} | "
            f"Ограничен: {'Да' if self.is_limited_account else 'Нет'}"
        )

class VkUser:
    """ООП-модель пользователя ВКонтакте с доступом ко всем метаданным."""

    def __init__(self, data: Dict[str, Any]):
        self._data = data

    # 🔹 Основные данные
    @property
    def id(self) -> int:
        return self._data.get("id")

    @property
    def first_name(self) -> str:
        return self._data.get("first_name", "")

    @property
    def last_name(self) -> str:
        return self._data.get("last_name", "")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def domain(self) -> str:
        return self._data.get("domain", "")

    @property
    def profile_url(self) -> str:
        return f"https://vk.com/{self.domain or 'id' + str(self.id)}"

    # 🔹 Демография
    @property
    def sex(self) -> str:
        return {1: "женский", 2: "мужской"}.get(self._data.get("sex"), "не указан")

    @property
    def bdate(self) -> Optional[str]:
        return self._data.get("bdate")

    @property
    def city(self) -> Optional[str]:
        return self._data.get("city", {}).get("title")

    @property
    def country(self) -> Optional[str]:
        return self._data.get("country", {}).get("title")

    @property
    def home_town(self) -> Optional[str]:
        return self._data.get("home_town")

    # 🔹 Социальные данные
    @property
    def followers(self) -> int:
        return self._data.get("followers_count", 0)

    @property
    def status(self) -> str:
        return self._data.get("status", "")

    @property
    def about(self) -> str:
        return self._data.get("about", "")

    @property
    def relation(self) -> str:
        relations = {
            0: "не указано", 1: "не женат/не замужем", 2: "есть друг/подруга",
            3: "помолвлен(а)", 4: "в браке", 5: "всё сложно",
            6: "в активном поиске", 7: "влюблён(а)", 8: "в гражданском браке"
        }
        return relations.get(self._data.get("relation"), "не указано")

    # 🔹 Контакты
    @property
    def mobile_phone(self) -> Optional[str]:
        return self._data.get("mobile_phone")

    @property
    def home_phone(self) -> Optional[str]:
        return self._data.get("home_phone")

    @property
    def site(self) -> Optional[str]:
        return self._data.get("site")

    @property
    def photo(self) -> str:
        return self._data.get("photo_max_orig", "")

    # 🔹 Образование и работа
    @property
    def university(self) -> str:
        return self._data.get("university_name", "")

    @property
    def faculty(self) -> str:
        return self._data.get("faculty_name", "")

    @property
    def graduation(self) -> Optional[int]:
        return self._data.get("graduation")

    @property
    def schools(self) -> List[Dict[str, Any]]:
        return self._data.get("schools", [])

    @property
    def career(self) -> List[Dict[str, Any]]:
        return self._data.get("career", [])

    @property
    def occupation(self) -> Optional[str]:
        occ = self._data.get("occupation")
        return occ.get("name") if occ else None

    # 🔹 Интересы
    @property
    def interests(self) -> str:
        return self._data.get("interests", "")

    @property
    def activities(self) -> str:
        return self._data.get("activities", "")

    @property
    def music(self) -> str:
        return self._data.get("music", "")

    @property
    def movies(self) -> str:
        return self._data.get("movies", "")

    @property
    def books(self) -> str:
        return self._data.get("books", "")

    @property
    def games(self) -> str:
        return self._data.get("games", "")

    @property
    def quotes(self) -> str:
        return self._data.get("quotes", "")

    # 🔹 Приватные и доп. поля
    @property
    def personal(self) -> Dict[str, Any]:
        return self._data.get("personal", {})

    @property
    def connections(self) -> Dict[str, Any]:
        return self._data.get("connections", {})

    # 🔹 Удобный вывод
    def summary(self) -> str:
        return (
            f"👤 {self.full_name}\n"
            f"Пол: {self.sex}\n"
            f"Дата рождения: {self.bdate or '—'}\n"
            f"Город: {self.city or '—'}, Страна: {self.country or '—'}\n"
            f"Статус: {self.status}\n"
            f"О себе: {self.about}\n"
            f"Подписчиков: {self.followers}\n"
            f"Профиль: {self.profile_url}"
        )


class ImageFormat:
    """Введите формат изображения. Поддерживаются: `.jpg`, `.webp`, `.gif`, `.bmp`, `.png`."""
    def __init__(self, format_: str):
        """Введите формат изображения. Поддерживаются: `.jpg`, `.webp`, `.gif`, `.bmp`, `.png`."""
        self.format_ = format_
        if format_ in ['.jpg', '.webp', '.gif', '.bmp', '.png']:
            return
        else:
            raise Exception("Неизвестный формат изображения.")

class RTMPServerInit:
    def __init__(self, url: str, key: str, user: str = None, password: str = None):
        """Ну, короче, инициализация класса для rtmp_livestream().\nurl: ссылОЧКА на RTMP. Пример: `rtmp://live.twitch.tv/app`.\nkey: ключ потока.\nuser: имя пользователя. Нигде не используется.\npassword: пароль. Нигде не используется."""
        self.key = key
        self.user = user
        self.password = password
        if url.startswith('rtmps://'):
            if not all([user, password]):
                self.url = url
            else:
                self.url = url.replace('rtmps://', f'rtmps://{user}:{password}@')
        else:
            if not all([user, password]):
                self.url = url
            else:
                self.url = url.replace('rtmp://', f'rtmp://{user}:{password}@')

class FaceInfo:
    def __init__(self, info: dict):
        self.info = info
    @property
    def gender(self):
        """Возвращаем пол человека на фотографии."""
        return self.info.get('gender')
    @property
    def race(self):
        """Возвращаем расу человека на фотографии."""
        return self.info.get('race')
    @property
    def age(self):
        """Возвращаем возраст человека на фотографии."""
        return self.info.get('age')
    @property
    def emotion(self):
        """Возвращаем эмоцию человека на фотографии."""
        return self.info.get('emotion')

class KworkOffer:
    def __init__(self, data: dict):
        self._data = data

    # Основные свойства для прямого доступа к простым полям
    @property
    def id(self) -> int:
        """ID оффера"""
        return self._data.get('id', 0)

    @property
    def status(self) -> str:
        """Статус оффера"""
        return self._data.get('status', '')

    @property
    def name(self) -> str:
        """Название оффера"""
        return self._data.get('name', '')

    @property
    def description(self) -> str:
        """Описание оффера"""
        return self._data.get('description', '')

    @property
    def price_limit(self) -> float:
        """Лимит цены"""
        return float(self._data.get('priceLimit', '0.00'))

    @property
    def possible_price_limit(self) -> int:
        """Возможный лимит цены"""
        return self._data.get('possiblePriceLimit', 0)

    @property
    def max_days(self) -> int:
        """Максимальная длительность выполнения в днях"""
        return int(self._data.get('max_days', '0'))

    @property
    def time_left(self) -> str:
        """Оставшееся время до истечения"""
        return self._data.get('timeLeft', '')

    @property
    def is_active(self) -> bool:
        """Активен ли оффер"""
        return self._data.get('isWantActive', False)

    @property
    def is_archived(self) -> bool:
        """Заархивирован ли оффер"""
        return self._data.get('isWantArchive', False)

    # Доступ к данным пользователя
    @property
    def user_id(self) -> int:
        """ID пользователя"""
        return self._data.get('user', {}).get('USERID', 0)

    @property
    def username(self) -> str:
        """Имя пользователя"""
        return self._data.get('user', {}).get('username', '')

    @property
    def user_profile_url(self) -> str:
        """URL профиля пользователя"""
        return self._data.get('wantUserGetProfileUrl', '')

    # Доступ к датам
    def get_date(self, date_type: str) -> str:
        """
        Получить дату из wantDates по типу (create, active, expire, reject)
        """
        return self._data.get('wantDates', {}).get(f'date{date_type.capitalize()}', '')

    @property
    def date_create(self) -> str:
        """Дата создания оффера"""
        return self.get_date('create')

    @property
    def date_active(self) -> str:
        """Дата активации оффера"""
        return self.get_date('active')

    @property
    def date_expire(self) -> str:
        """Дата истечения оффера"""
        return self.get_date('expire')

    # Доступ к статусу (altStatusHint)
    @property
    def status_color(self) -> str:
        """Цвет статуса"""
        return self._data.get('altStatusHint', {}).get('color', '')

    @property
    def status_title(self) -> str:
        """Название статуса"""
        return self._data.get('altStatusHint', {}).get('title', '')

    # Доступ к данным о бейджах пользователя
    def get_user_badges(self) -> list[dict]:
        """Список бейджей пользователя"""
        return self._data.get('user', {}).get('badges', [])

    @property
    def user_badge_titles(self) -> list[str]:
        """Список названий бейджей пользователя"""
        return [badge.get('badge', {}).get('title', '') for badge in self.get_user_badges()]

    # Доступ к статистике
    @property
    def wants_count(self) -> int:
        """Количество офферов пользователя"""
        return int(self._data.get('user', {}).get('data', {}).get('wants_count', '0'))

    @property
    def wants_hired_percent(self) -> int:
        """Процент нанятых по офферам"""
        return int(self._data.get('user', {}).get('data', {}).get('wants_hired_percent', '0'))

    # Доступ к категориям и просмотрам
    @property
    def category_id(self) -> str:
        """ID категории"""
        return self._data.get('category_id', '')

    @property
    def views(self) -> int:
        """Количество просмотров"""
        return int(self._data.get('views_dirty', '0'))

    # Доступ к доступным длительностям
    @property
    def available_durations(self) -> list[int]:
        """Список доступных длительностей выполнения"""
        return self._data.get('availableDurations', [])

    # Метод для проверки, есть ли портфолио
    @property
    def has_portfolio(self) -> bool:
        """Доступно ли портфолио"""
        return self._data.get('hasPortfolioAvailable', False)
    
    @property
    def url(self) -> str:
        """Ссылка на кворк."""
        return f'https://kwork.ru/projects/{self.id}'
    
    @property
    def dictify(self) -> dict:
        """Возвращаем словарь с кворком."""
        return self._data

class Resolution:
    def __init__(self, data: dict):
        self.data = data
    @property
    def height(self) -> int:
        """Возвращает высоту изображения."""
        return self.data.get('height')
    @property
    def width(self) -> int:
        """Возвращает ширину изображения."""
        return self.data.get('width')
    @property
    def orientation(self):
        """Возвращает ориентацию.\n0 - горизонтальная, 1 - вертикальная, 2 - квадратная."""
        if self.width > self.height:
            return 0
        elif self.width < self.height:
            return 1
        else:
            return 2

class YandexImage:
    def __init__(self, image: dict):
        self.image = image
    def get_image(self) -> bytes:
        """Изображение в байтах."""
        return self.image.get('data')
    def get_url(self) -> str:
        """Ссылка на изображение."""
        return self.image.get('url')
    def get_resolution(self) -> Resolution:
        """Возвращает высоту, ширину и ориентацию изображения."""
        image = Image.open(io.BytesIO(self.get_image()))
        resolution = image.size
        return Resolution({"width":resolution[0], 'height':resolution[1]})
    def get_size_mb(self):
        """Возвращает размер картинки в MB."""
        bytes_size = len(self.get_image()) 
        mbs = bytes_size / (1024 * 1024)
        return mbs
    def get_format(self):
        """Возвращает формат изображения."""
        image = Image.open(io.BytesIO(self.get_image()))
        return image.format.lower()
    def download(self, dir: str, name: str = None):
        """Просто скачаем локально.\ndir: директория. Если она не существует, мы создадим ее.\nname: имя изображения. Оно будет сгенерировано автоматически, если не указано."""
        if not os.path.exists(dir):
            os.mkdir(dir)
        if name:
            file = open(os.path.join(dir, f'{name}.jpg'), 'wb')
            file.write(self.get_image())
            file.close()
        else:
            r = random.random()
            file = open(os.path.join(dir, f'{r}.jpg'), 'wb')
            file.write(self.get_image())
            file.close()

class Cripto():
    """Класс со списком криптовалют, которые доступны для функции `crypto_price`.\nBITKOIN, USDT, DOGECOIN, HAMSTERCOIN"""
    BITKOIN = 'bitcoin'
    USDT = 'tether'
    DOGE = 'dogecoin'
    HMSTR = 'hamster'

class WBProduct:
    def __init__(self, data: dict):
        self.data = data
        self._raw_price = data.get('sizes', [{}])[0].get('price', {})

    @property
    def id(self) -> int:
        """ID товара"""
        return self.data.get('id', 0)

    @property
    def name(self) -> str:
        """Название товара"""
        return self.data.get('name', 'Без названия')

    @property
    def brand(self) -> str:
        """Бренд товара"""
        return self.data.get('brand', 'Без бренда')

    @property
    def price(self) -> float:
        """Финальная цена в рублях"""
        return self._raw_price.get('product', 0) / 100

    @property
    def basic_price(self) -> float:
        """Цена без скидок в рублях"""
        return self._raw_price.get('basic', 0) / 100

    @property
    def rating(self) -> float:
        """Рейтинг товара"""
        return float(self.data.get('reviewRating', 0))

    @property
    def feedbacks(self) -> int:
        """Количество отзывов"""
        return self.data.get('feedbacks', 0)

    @property
    def url(self) -> str:
        """Ссылка на товар"""
        return f"https://www.wildberries.ru/catalog/{self.id}/detail.aspx"

    @property
    def discount_percent(self) -> int:
        """Процент скидки"""
        if self.basic_price > 0:
            return int(100 - (self.price / self.basic_price * 100))
        return 0

    def __repr__(self):
        return f"<WBProduct: {self.name[:20]}... - {self.price}₽>"

class GeoFeature:
    """Класс для хранения информации о месте"""
    def __init__(self, name: str, lat: float, lon: float, address: str, distance: float, category: str):
        self.name = name
        self.lat = lat
        self.lon = lon
        self.address = address
        self.distance = distance
        self.category = category
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'lat': self.lat,
            'lon': self.lon,
            'address': self.address,
            'distance': round(self.distance, 2),
            'category': self.category,
            'maps_url': f"https://www.google.com/maps/?q={self.lat},{self.lon}"
        }

class Tweet:
    """Класс для хранения твиттов."""
    def __init__(self, data: dict, username: str):
        self.data = data
        self.username = username
    @property
    def text(self):
        return self.data.get("text")
    @property
    def created_at(self):
        return self.data.get("created_at")
    @property
    def author(self):
        return self.data.get("author", {}).get("screen_name", self.username)
    @property
    def id(self):
        return self.data.get("id")
    @property
    def post_url(self):
        return self.data.get("url") or f"https://x.com/{self.username}/status/{self.id}"

class TweetsNotFound(Exception):
    pass

class TwitterNotFoundUser(Exception):
    pass

class Waifu:
    """Класс для хранения Waifu."""
    def __init__(self, bytes_: bytes):
        self.bytes = bytes_
    @property
    def chan(self):
        return self.bytes

# =============================================================================
# Minecraft bot — ООП-модели
# =============================================================================

class Vec3:
    """Трёхмерный вектор (позиция в мире Minecraft)."""
    __slots__ = '_x', '_y', '_z'

    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0):
        self._x = float(x)
        self._y = float(y)
        self._z = float(z)

    @property
    def x(self) -> float:
        return self._x

    @property
    def y(self) -> float:
        return self._y

    @property
    def z(self) -> float:
        return self._z

    @property
    def as_tuple(self) -> tuple:
        return (self._x, self._y, self._z)

    @property
    def as_block(self) -> tuple:
        """Целочисленные координаты блока под ногами."""
        import math
        return (math.floor(self._x), math.floor(self._y), math.floor(self._z))

    def distance_to(self, other: "Vec3") -> float:
        import math
        return math.sqrt((self._x - other._x) ** 2 +
                         (self._y - other._y) ** 2 +
                         (self._z - other._z) ** 2)

    def __repr__(self):
        return "Vec3(%.2f, %.2f, %.2f)" % (self._x, self._y, self._z)

    def __eq__(self, other):
        return isinstance(other, Vec3) and self.as_tuple == other.as_tuple

    def __hash__(self):
        return hash(self.as_tuple)


class Look:
    """Направление взгляда (yaw, pitch)."""
    __slots__ = '_yaw', '_pitch'

    def __init__(self, yaw: float = 0.0, pitch: float = 0.0):
        self._yaw = float(yaw)
        self._pitch = float(pitch)

    @property
    def yaw(self) -> float:
        return self._yaw

    @property
    def pitch(self) -> float:
        return self._pitch

    @property
    def as_tuple(self) -> tuple:
        return (self._yaw, self._pitch)

    def __repr__(self):
        return "Look(yaw=%.2f, pitch=%.2f)" % (self._yaw, self._pitch)


class Pose:
    """Позиция + взгляд бота."""
    __slots__ = '_position', '_look'

    def __init__(self, position: Vec3 = None, look: Look = None):
        self._position = position or Vec3()
        self._look = look or Look()

    @property
    def position(self) -> Vec3:
        return self._position

    @property
    def look(self) -> Look:
        return self._look

    @property
    def x(self) -> float:
        return self._position.x

    @property
    def y(self) -> float:
        return self._position.y

    @property
    def z(self) -> float:
        return self._position.z

    @property
    def yaw(self) -> float:
        return self._look.yaw

    @property
    def pitch(self) -> float:
        return self._look.pitch

    def __repr__(self):
        return "Pose(%r, %r)" % (self._position, self._look)


class Health:
    """Здоровье, голод, насыщение."""
    __slots__ = '_health', '_food', '_saturation'

    def __init__(self, health: float = 20.0, food: int = 20,
                 saturation: float = 5.0):
        self._health = float(health)
        self._food = int(food)
        self._saturation = float(saturation)

    @property
    def health(self) -> float:
        return self._health

    @property
    def food(self) -> int:
        return self._food

    @property
    def saturation(self) -> float:
        return self._saturation

    @property
    def is_alive(self) -> bool:
        return self._health > 0

    @property
    def is_hungry(self) -> bool:
        return self._food < 20

    @property
    def hearts(self) -> float:
        return self._health / 2.0

    def __repr__(self):
        return "Health(hp=%.1f, food=%d, sat=%.1f)" % (
            self._health, self._food, self._saturation)


class Player:
    """Игрок на сервере."""
    __slots__ = '_uuid', '_name', '_ping', '_gamemode', '_display_name'

    def __init__(self, uuid_: str, name: str = None, ping: int = None,
                 gamemode: int = None, display_name: str = None):
        self._uuid = str(uuid_)
        self._name = name
        self._ping = ping
        self._gamemode = gamemode
        self._display_name = display_name

    @property
    def uuid(self) -> str:
        return self._uuid

    @property
    def name(self) -> str | None:
        return self._name

    @property
    def ping(self) -> int | None:
        return self._ping

    @property
    def gamemode(self) -> int | None:
        return self._gamemode

    @property
    def display_name(self) -> str | None:
        return self._display_name

    def __repr__(self):
        return "Player(uuid=%r, name=%r, ping=%r)" % (
            self._uuid, self._name, self._ping)


class ChatEvent:
    """Событие входящего чата."""
    __slots__ = '_sender', '_uuid', '_message', '_raw', '_cancelled'

    def __init__(self, sender: str, uuid_: str, message: str, raw=None):
        self._sender = sender or ''
        self._uuid = uuid_ or ''
        self._message = message or ''
        self._raw = raw
        self._cancelled = False

    @property
    def sender(self) -> str:
        return self._sender

    @property
    def uuid(self) -> str:
        return self._uuid

    @property
    def message(self) -> str:
        return self._message

    @property
    def raw(self):
        return self._raw

    @property
    def command(self) -> str | None:
        """Команда, если сообщение начинается с '!'."""
        msg = self._message.strip()
        if msg.startswith('!'):
            return msg[1:].split()[0].lower()
        return None

    @property
    def args(self) -> list[str]:
        """Аргументы команды."""
        msg = self._message.strip()
        if msg.startswith('!'):
            parts = msg[1:].split()
            return parts[1:] if len(parts) > 1 else []
        return []

    @property
    def cancelled(self) -> bool:
        return self._cancelled

    def cancel(self) -> bool:
        """Прерывает цепочку обработчиков."""
        self._cancelled = True
        return True

    def __repr__(self):
        return "ChatEvent(sender=%r, message=%r)" % (
            self._sender, self._message)


class SystemChatEvent:
    """Системное сообщение (не от игрока)."""
    __slots__ = '_message', '_is_action_bar'

    def __init__(self, message: str, is_action_bar: bool = False):
        self._message = message or ''
        self._is_action_bar = is_action_bar

    @property
    def message(self) -> str:
        return self._message

    @property
    def is_action_bar(self) -> bool:
        return self._is_action_bar

    def __repr__(self):
        return "SystemChatEvent(%r)" % (self._message,)


class LoginEvent:
    """Успешный вход на сервер."""
    __slots__ = '_username', '_uuid'

    def __init__(self, username: str, uuid_: str):
        self._username = username
        self._uuid = uuid_

    @property
    def username(self) -> str:
        return self._username

    @property
    def uuid(self) -> str:
        return self._uuid

    def __repr__(self):
        return "LoginEvent(username=%r)" % (self._username,)


class SpawnEvent:
    """Вход в мир."""
    __slots__ = '_entity_id', '_game_mode', '_dimension', '_world_name'

    def __init__(self, entity_id: int, game_mode: int = None,
                 dimension=None, world_name: str = None):
        self._entity_id = entity_id
        self._game_mode = game_mode
        self._dimension = dimension
        self._world_name = world_name

    @property
    def entity_id(self) -> int:
        return self._entity_id

    @property
    def game_mode(self) -> int | None:
        return self._game_mode

    @property
    def dimension(self):
        return self._dimension

    @property
    def world_name(self) -> str | None:
        return self._world_name

    def __repr__(self):
        return "SpawnEvent(entity_id=%r)" % (self._entity_id,)


class PositionEvent:
    """Изменение позиции бота."""
    __slots__ = '_pose',

    def __init__(self, pose: Pose):
        self._pose = pose

    @property
    def pose(self) -> Pose:
        return self._pose

    @property
    def position(self) -> Vec3:
        return self._pose.position

    @property
    def look(self) -> Look:
        return self._pose.look

    @property
    def x(self) -> float:
        return self._pose.x

    @property
    def y(self) -> float:
        return self._pose.y

    @property
    def z(self) -> float:
        return self._pose.z

    def __repr__(self):
        return "PositionEvent(%r)" % (self._pose,)


class HealthEvent:
    """Изменение здоровья."""
    __slots__ = '_health',

    def __init__(self, health: Health):
        self._health = health

    @property
    def health(self) -> Health:
        return self._health

    @property
    def hp(self) -> float:
        return self._health.health

    @property
    def food(self) -> int:
        return self._health.food

    @property
    def saturation(self) -> float:
        return self._health.saturation

    def __repr__(self):
        return "HealthEvent(%r)" % (self._health,)


class PlayerListEvent:
    """Изменение списка игроков."""
    __slots__ = '_players',

    def __init__(self, players: dict[str, Player]):
        self._players = players

    @property
    def players(self) -> dict[str, Player]:
        return self._players

    @property
    def count(self) -> int:
        return len(self._players)

    def get(self, name_or_uuid: str) -> Player | None:
        for p in self._players.values():
            if p.uuid == name_or_uuid or p.name == name_or_uuid:
                return p
        return None

    def __repr__(self):
        return "PlayerListEvent(count=%d)" % (self.count,)


class DisconnectEvent:
    """Отключение от сервера."""
    __slots__ = '_reason', '_source'

    def __init__(self, reason: str = None, source: str = 'server'):
        self._reason = reason
        self._source = source

    @property
    def reason(self) -> str | None:
        return self._reason

    @property
    def source(self) -> str:
        return self._source

    def __repr__(self):
        return "DisconnectEvent(reason=%r)" % (self._reason,)


class TickEvent:
    """Тик бота."""
    __slots__ = '_bot', '_dt'

    def __init__(self, bot, dt: float):
        self._bot = bot
        self._dt = dt

    @property
    def bot(self):
        return self._bot

    @property
    def dt(self) -> float:
        return self._dt

    def __repr__(self):
        return "TickEvent(dt=%.3f)" % (self._dt,)


class ErrorEvent:
    """Ошибка в сетевом потоке."""
    __slots__ = '_error', '_exc_info'

    def __init__(self, error, exc_info=None):
        self._error = error
        self._exc_info = exc_info

    @property
    def error(self):
        return self._error

    @property
    def exc_info(self):
        return self._exc_info

    def __repr__(self):
        return "ErrorEvent(%r)" % (self._error,)


class ServerInfo:
    """Результат запроса статуса сервера."""
    __slots__ = '_data',

    def __init__(self, data: dict):
        self._data = data or {}

    @property
    def version(self) -> str | None:
        return (self._data.get('version') or {}).get('name')

    @property
    def protocol(self) -> int | None:
        return (self._data.get('version') or {}).get('protocol')

    @property
    def players_online(self) -> int:
        return (self._data.get('players') or {}).get('online', 0)

    @property
    def players_max(self) -> int:
        return (self._data.get('players') or {}).get('max', 0)

    @property
    def motd(self) -> str:
        d = self._data.get('description')
        return d

    @property
    def icon(self) -> str | None:
        return self._data.get('favicon')

    @property
    def raw(self) -> dict:
        return self._data

    def __repr__(self):
        return "ServerInfo(version=%r, %d/%d)" % (
            self.version, self.players_online, self.players_max)

class IpData:
    def __init__(self, data: dict):
        self.data = data
    @property
    def status(self):
        return self.data.get('Status')
    @property
    def country(self):
        return self.data.get('Country')
    @property
    def countrycode(self):
        return self.data.get("Countrycode")
    @property
    def region(self):
        return self.data.get("Region")
    @property
    def regionname(self):
        return self.data.get('Regionname')
    @property
    def city(self):
        return self.data.get('City')
    @property
    def lat(self):
        return self.data.get('Lat')
    @property
    def lon(self):
        return self.data.get('Lon')
    @property
    def isp(self):
        return self.data.get('Isp')

@dataclass
class WeatherData:
    temp: float
    weather: str
    weather_code: int
    wind_direction: str
    time_of_data: str
    wind_speed: float

    @property
    def temperature(self) -> float:
        return self.temp

    @property
    def time(self) -> str:
        return self.time_of_data

    @property
    def wind(self) -> float:
        return self.wind_speed

    @property
    def wind_dir(self) -> str:
        return self.wind_direction

    @property
    def code(self) -> int:
        return self.weather_code

    def to_dict(self) -> dict:
        return {
            'temp': self.temp,
            'weather': self.weather,
            'weather_code': self.weather_code,
            'wind_direction': self.wind_direction,
            'time_of_data': self.time_of_data,
            'wind_speed': self.wind_speed,
        }

from dataclasses import field

@dataclass
class Thumbnail:
    url: str
    width: Optional[int] = None
    height: Optional[int] = None


@dataclass
class Thumbnails:
    default: Optional[Thumbnail] = None
    medium: Optional[Thumbnail] = None
    high: Optional[Thumbnail] = None
    standard: Optional[Thumbnail] = None
    maxres: Optional[Thumbnail] = None


@dataclass
class Localized:
    title: str
    description: str


@dataclass
class Snippet:
    title: str
    description: str
    custom_url: Optional[str] = None
    published_at: Optional[str] = None
    thumbnails: Optional[Thumbnails] = None
    localized: Optional[Localized] = None
    country: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict) -> "Snippet":
        thumbs_raw = d.get("thumbnails", {}) or {}
        thumbs = Thumbnails(
            **{
                k: Thumbnail(**v)
                for k, v in thumbs_raw.items()
                if k in Thumbnails.__dataclass_fields__
            }
        )
        localized = Localized(**d["localized"]) if d.get("localized") else None
        return cls(
            title=d.get("title", ""),
            description=d.get("description", ""),
            custom_url=d.get("customUrl"),
            published_at=d.get("publishedAt"),
            thumbnails=thumbs if thumbs_raw else None,
            localized=localized,
            country=d.get("country"),
        )


@dataclass
class Statistics:
    view_count: int = 0
    subscriber_count: Optional[int] = None
    hidden_subscriber_count: bool = False
    video_count: int = 0

    @classmethod
    def from_dict(cls, d: dict) -> "Statistics":
        return cls(
            view_count=int(d.get("viewCount", 0)),
            subscriber_count=(
                int(d["subscriberCount"]) if "subscriberCount" in d else None
            ),
            hidden_subscriber_count=d.get("hiddenSubscriberCount", False),
            video_count=int(d.get("videoCount", 0)),
        )


@dataclass
class Channel:
    kind: str
    etag: str
    id: str
    snippet: Optional[Snippet] = None
    statistics: Optional[Statistics] = None

    @classmethod
    def from_dict(cls, d: dict) -> "Channel":
        return cls(
            kind=d.get("kind", ""),
            etag=d.get("etag", ""),
            id=d.get("id", ""),
            snippet=Snippet.from_dict(d["snippet"]) if d.get("snippet") else None,
            statistics=(
                Statistics.from_dict(d["statistics"]) if d.get("statistics") else None
            ),
        )


@dataclass
class PageInfo:
    total_results: int = 0
    results_per_page: int = 0

    @classmethod
    def from_dict(cls, d: dict) -> "PageInfo":
        return cls(
            total_results=d.get("totalResults", 0),
            results_per_page=d.get("resultsPerPage", 0),
        )


@dataclass
class ChannelListResponse:
    kind: str
    etag: str
    page_info: PageInfo
    items: list = field(default_factory=list)

    @property
    def total_results(self) -> int:
        return self.page_info.total_results

    @property
    def found(self) -> bool:
        return len(self.items) > 0

    @classmethod
    def from_dict(cls, d: dict) -> "ChannelListResponse":
        return cls(
            kind=d.get("kind", ""),
            etag=d.get("etag", ""),
            page_info=PageInfo.from_dict(d.get("pageInfo", {})),
            items=[Channel.from_dict(i) for i in d.get("items", [])],
        )

from dataclasses import asdict

@dataclass
class Person:
    name: str
    age: int
    work_place: str
    work_class: str
    address: str
    postal_code: str
    telephone_number: str
    useragent: str
    number_card: str
    provider_of_card: str
    expire_card: str
    inn: str
    orgn: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_faker(cls, faker, age_t: int) -> "Person":
        return cls(
            name=faker.name(),
            age=age_t,
            work_place=faker.company(),
            work_class=faker.job().lower(),
            address=f"Российская Федерация, {faker.address()}",
            postal_code=faker.address()[-6:],
            telephone_number=faker.phone_number(),
            useragent=faker.user_agent(),
            number_card=faker.credit_card_number(),
            provider_of_card=faker.credit_card_provider(),
            expire_card=faker.credit_card_expire(),
            inn=faker.businesses_inn(),
            orgn=faker.businesses_ogrn(),
        )

@dataclass
class PhotoMetadata:
    country: Optional[str] = None
    region: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    full_address: Optional[str] = None
    postcode: Optional[str] = None
    datetime = None

    def to_dict(self) -> dict:
        return {
            "country": self.country,
            "region": self.region,
            "district": self.district,
            "city": self.city,
            "full_address": self.full_address,
            "postcode": self.postcode,
            "datetime": self.datetime.isoformat() if self.datetime else None,
        }

    @classmethod
    def from_nominatim(cls, json: dict, datetime_original) -> "PhotoMetadata":
        addr = json.get("address", {}) or {}
        return cls(
            country=addr.get("country"),
            region=addr.get("state"),
            district=addr.get("district") or addr.get("county"),
            city=addr.get("city") or addr.get("town") or addr.get("village"),
            full_address=json.get("display_name"),
            postcode=addr.get("postcode"),
            datetime=datetime_original,
        )

@dataclass
class VKPost:
    text: str
    post_id: int
    owner_id: int
    link: str
    views: int = 0
    reposts: int = 0
    likes: int = 0

    @property
    def url(self) -> str:
        """Короткая ссылка на пост вида https://vk.com/wall-123_456."""
        return f"https://vk.com/wall{self.owner_id}_{self.post_id}"

    @property
    def likes_and_reposts(self) -> int:
        return self.likes + self.reposts

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "post_id": self.post_id,
            "owner_id": self.owner_id,
            "link": self.link,
            "views": self.views,
            "reposts": self.reposts,
            "likes": self.likes,
        }

    @classmethod
    def from_vk(cls, item: dict, group_id: Optional[int] = None) -> "VKPost":
        """
        Собирает пост из объекта ответа VK API (wall.get / wall.getById).
        group_id — если пост от сообщества и в item нет owner_id (бывает при некоторых вызовах).
        """
        owner_id = item.get("owner_id", group_id)
        post_id = item["id"]
        likes = (item.get("likes") or {}).get("count", 0)
        reposts = (item.get("reposts") or {}).get("count", 0)
        views = (item.get("views") or {}).get("count", 0)

        return cls(
            text=item.get("text", ""),
            post_id=post_id,
            owner_id=owner_id,
            link=f"https://vk.com/wall{owner_id}_{post_id}",
            views=views,
            reposts=reposts,
            likes=likes,
        )