# -*- coding: utf-8 -*-
"""
florestbotfunctions 1.9.7
===================

Библиотека для ботоводов и не только: 100+ готовых функций для Telegram-ботов,
парсинга, работы с ИИ, изображениями, видео, музыкой, Minecraft и многим другим.

Основной класс — ``FunctionsObject`` (синхронный) и его асинхронный аналог
``AsyncFunctionsObject`` (устарел — используйте ``FunctionsObject.asyncify()``).

Возможности
-----------
Искусственный интеллект:
    ``gemini_req`` — бесплатный доступ к Gemini;
    ``ai`` — GigaChat (текст + голос);
    ``generate_image`` — генерация изображений через GigaChat;
    ``ollama_req`` — работа с локальными моделями через Ollama;
    ``image_text_recognition`` — распознавание текста (Google Vision);
    ``info_about_faces_on_photo`` — определение пола, возраста, эмоций, расы;
    ``remove_background`` — удаление фона с фото.

Работа с изображениями:
    ``create_demotivator`` — демотиваторы;
    ``photo_make_black`` — чёрно-белое фото;
    ``create_qr`` — генерация QR-кодов;
    ``add_watermark`` / ``remove_watermark`` — водяные знаки;
    ``photo_upscale`` — апскейл через Pillow;
    ``change_format_of_photo`` — конвертация форматов.

Медиа и видео:
    ``download_video`` / ``search_videos`` — YouTube;
    ``youtube_playlist_download`` — плейлисты;
    ``summarize_video`` — краткий пересказ видео через AI;
    ``download_tiktok_video``, ``twitch_clips_download``,
    ``vk_rutube_dzen_video_download`` — скачивание с разных платформ;
    ``rtmp_livestream`` — стриминг на RTMP-сервер через FFmpeg.

Парсинг и сеть:
    ``parsing_site``, ``google_photo_parsing``, ``article_parsing``,
    ``rss_news_get``, ``wb_search`` (Wildberries), ``parse_kwork``,
    ``hotmc_search`` / ``parse_hotmc``, ``duckduckgo_search``,
    ``get_orgs_in_loc`` (OpenStreetMap), ``get_tweets``.

Социальные сети и сервисы:
    ``searching_musics_vk``, ``get_last_post``, ``get_vk_user`` — VK;
    ``get_steam_account`` — Steam;
    ``get_charts`` — чарты Яндекс.Музыки;
    ``tracking_youtube_author`` — отслеживание новых видео.

Утилиты:
    ``deanon`` — геолокация по IP;
    ``check_weather`` — погода (Open-Meteo);
    ``crypto_price`` — курсы криптовалют;
    ``generate_password`` / ``password_check`` / ``generate_nitro``;
    ``fake_human`` — фейковый гражданин РФ;
    ``bmi``, ``link_on_user``, ``cut_link``;
    ``send_mail`` / ``email_mass_send`` — почта;
    ``text_to_speech`` / ``speech_to_text`` — озвучка и распознавание речи;
    ``alarm_clock``, ``cpp_compiler``, ``python_exe_compiler``;
    ``unpack_zip_jar_apk_others``, ``real_info_of_photo`` (EXIF-геоданные).

Minecraft:
    ``minecraft_server_info`` — статус сервера;
    ``rcon_send`` — команды через RCON;
    ``MinecraftBot`` (из ``.florest_minecraft``) — полноценный бот на базе pyCraft.

Утилитарные классы (``.utils``):
    ``CodeEditor`` — простой редактор кода на tkinter с подсветкой Python;
    ``AsyncYandexParser`` — асинхронный парсер Яндекс.Картинок;
    ``TelethonThings`` — парсинг участников групп и массовая рассылка в Telegram.

Пример
------
>>> from florestbotfunctions import FunctionsObject
>>> bot = FunctionsObject(google_api_key="...", gigachat_key="...", gigachat_id="...")
>>> bot.check_weather("Москва")

Асинхронное использование:
>>> import asyncio
>>> async def main():
...     result = await bot.asyncify(bot.check_weather, "Москва")
...     print(result)
>>> asyncio.run(main())

Зависимости
-----------
Основные: ``g4f``, ``requests``, ``aiohttp``, ``Pillow``, ``yt-dlp``,
``pytubefix``, ``gtts``, ``qrcode``, ``faker``, ``beautifulsoup4``,
``feedparser``, ``newspaper3k``, ``vk_api``, ``vkpymusic``, ``aiosmtplib``,
``speech_recognition``, ``pygame``, ``mcrcon`` / ``aiomcrcon``,
``mcstatus``, ``ollama``, ``rembg``, ``deepface``, ``opencv-python``,
``telethon``, ``selenium``, ``webdriver-manager``, ``yt-dlp``;
для Minecraft-бота — ``pyCraft`` и ``pynbt`` (опционально).

Лицензия
--------
The Unlicense — делайте что хотите, без гарантий.

Автор
-----
FlorestDev (Kirill Borisenko) — https://florest.dev
Бот: https://t.me/postbotflorestbot (не работает, дадим память.)
"""
from .florest_dataclasses import *
from .functions import *
from .utils import *
from .async_functions import *
from .florest_minecraft import *