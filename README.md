# florestbotfunctions

Библиотека для ботоводов и не только: **100+ готовых функций** для Telegram-ботов, парсинга, работы с ИИ, изображениями, видео, музыкой, Minecraft и многим другим.

**Автор:** FlorestDev (Kirill Borisenko) — https://florest.dev
**Лицензия:** The Unlicense

---

## Установка зависимостей

```bash
pip install -r libraries.txt
```

Для Minecraft-бота дополнительно: `pyCraft`, `pynbt` (опционально).

---

## Быстрый старт

```python
from florestbotfunctions import FunctionsObject

bot = FunctionsObject(
    google_api_key="...",
    gigachat_key="...",
    gigachat_id="...",
)

print(bot.check_weather("Москва"))
print(bot.gpt_4o_req("Привет, как дела?"))
```

### Асинхронный запуск

Любую функцию можно вызвать асинхронно через `asyncify`:

```python
import asyncio
from florestbotfunctions import FunctionsObject

bot = FunctionsObject()

async def main():
    result = await bot.asyncify(bot.check_weather, "Москва")
    print(result)

asyncio.run(main())
```

> Класс `AsyncFunctionsObject` устарел — используйте `FunctionsObject.asyncify()`.

---

## Параметры конструктора

| Параметр | Описание |
|---|---|
| `proxies` | Прокси для HTTPS-запросов |
| `html_headers` | Заголовки запросов |
| `google_api_key` | API-ключ Google (Vision, YouTube) |
| `gigachat_key` / `gigachat_id` | Доступ к GigaChat (Сбер) |
| `username_mail` / `mail_passwd` | Почта и SMTP-ключ |
| `speech_to_text_key` | Ключ Google Speech-to-Text |
| `vk_token` | Токен VK API |
| `rcon_ip` / `rcon_port` / `rcon_password` | Доступ к RCON Minecraft |
| `whisper_model` | Модель Whisper (например, `tiny`) |
| `ollama_active` | Включить клиент Ollama |

---

## Возможности

### Искусственный интеллект
- `gpt_4o_req` — GPT-4o-mini через g4f (текст + распознавание изображений)
- `deepseek_v3_0324` — DeepSeek-v3 (режимы `auto` / `toxic` / `non-toxic`)
- `gemini_req` — бесплатный доступ к Gemini
- `ai` — GigaChat (текст + голос)
- `generate_image` — генерация картинок через GigaChat
- `flux_pro_gen` — генерация через Flux Pro
- `ollama_req` — локальные модели через Ollama
- `image_text_recognition` — распознавание текста (Google Vision)
- `info_about_faces_on_photo` — пол, возраст, эмоции, раса (DeepFace)
- `remove_background` — удаление фона (rembg)

### Изображения
- `create_demotivator`, `photo_make_black`, `create_qr`
- `add_watermark` / `remove_watermark`
- `photo_upscale`, `change_format_of_photo`
- `real_info_of_photo` — EXIF-геоданные

### Медиа и видео
- `download_video`, `search_videos`, `youtube_playlist_download`
- `summarize_video` — краткий пересказ видео через AI
- `download_tiktok_video`, `twitch_clips_download`, `vk_rutube_dzen_video_download`
- `rtmp_livestream` — стриминг на RTMP через FFmpeg

### Парсинг и сеть
- `parsing_site`, `google_photo_parsing`, `article_parsing`
- `rss_news_get`, `wb_search` (Wildberries), `parse_kwork`
- `hotmc_search` / `parse_hotmc`
- `duckduckgo_search`, `get_orgs_in_loc` (OpenStreetMap), `get_tweets`

### Соцсети и сервисы
- `searching_musics_vk`, `get_last_post`, `get_vk_user`
- `get_steam_account`, `get_charts`
- `tracking_youtube_author`

### Утилиты
- `deanon` — геолокация по IP
- `check_weather` — погода (Open-Meteo)
- `crypto_price` — курсы криптовалют
- `generate_password`, `password_check`, `generate_nitro`
- `fake_human` — фейковый гражданин РФ
- `bmi`, `link_on_user`, `cut_link`
- `send_mail` / `email_mass_send`
- `text_to_speech` / `speech_to_text`
- `alarm_clock`, `cpp_compiler`, `python_exe_compiler`
- `unpack_zip_jar_apk_others`

### Minecraft
- `minecraft_server_info` — статус сервера
- `rcon_send` — команды через RCON
- `MinecraftBot` — полноценный бот на pyCraft с системой событий (1.8-1.15.2 ~ примерно)

```python
from florestbotfunctions import MinecraftBot

bot = MinecraftBot("localhost", nickname="Steve")

@bot.on("chat")
def on_chat(event):
    print(f"{event.sender} -> {event.message}")

@bot.on("spawn")
def on_spawn(event):
    bot.chat("Привет!")

bot.run()
```

### Утилитарные классы (`utils`)
- `CodeEditor` — редактор кода на tkinter с подсветкой Python
- `AsyncYandexParser` — асинхронный парсер Яндекс.Картинок
- `TelethonThings` — парсинг участников групп и массовая рассылка в Telegram

---

## Примеры

```python
from florestbotfunctions import FunctionsObject, Cripto, ImageFormat, RTMPServerInit

bot = FunctionsObject(vk_token="...", username_mail="...", mail_passwd="...")

# Криптовалюта
print(bot.crypto_price(Cripto.BITKOIN, 'usd'))

# Погода
print(bot.check_weather({"lat": 55.75, "lon": 37.61}))

# Парсинг новостей
for news in bot.rss_news_get():
    print(news.title, news.link)

# Steam
acc = bot.get_steam_account("gabelogannewell")
print(acc)  # SteamUser(...)

# Поиск в DuckDuckGo
for r in bot.duckduckgo_search("python asyncio", max_results=5):
    print(r.title, r.href)

# Сокращение ссылки
print(bot.cut_link("https://example.com/very/long/url"))

# Смена формата фото
new_bytes = bot.change_format_of_photo(photo_bytes, ImageFormat(".webp"))

# Стриминг на RTMP
server = RTMPServerInit("rtmp://live.twitch.tv/app", key="live_xxx")
bot.rtmp_livestream(video_bytes, server)
```

---

## Примечания

- Для функций, требующих ключи (Google, GigaChat, VK, RCON), их нужно передать в конструктор.
- Функции с листенерами/декораторами (`detect_new_kworks`, `register_hotmc_votes_listener`, `donations_alert`) асинхронно через `asyncify` запускать не рекомендуется.
- `donations_alert` требует `donationalerts`; `duckduckgo_search` — `duckduckgo-search`.
