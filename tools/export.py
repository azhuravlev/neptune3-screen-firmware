"""Экспорт screen.HMI в текст по страницам (text/) на любой ОС.

Nextion2Text декодирует строки кодировкой "ansi", которая есть только в
Python под Windows. Здесь "ansi" подменяется на UTF-8: в этой кодировке
редактор TJC сохраняет проект (видно в его статусной строке).

Запуск из корня репозитория: python3 tools/export.py
"""

import codecs
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTF8 = codecs.lookup("utf-8")
# Поля имён — C-строки фиксированной длины, после NUL лежит мусор: режем по NUL
ANSI = codecs.CodecInfo(
    name="ansi",
    encode=UTF8.encode,
    decode=lambda data, errors="strict": UTF8.decode(
        bytes(data).split(b"\0", 1)[0], errors
    ),
)

codecs.register(lambda name: ANSI if name == "ansi" else None)
sys.argv = [
    "Nextion2Text.py",
    "-i", str(ROOT / "screen.HMI"),
    "-o", str(ROOT / "text"),
    "-d",  # удалить старый экспорт: удалённая страница пропадёт и из текста
    "-p", "visual",
]
runpy.run_path(str(Path(__file__).with_name("Nextion2Text.py")), run_name="__main__")
