"""Модуль с бывшим «унаследованным» кодом после рефакторинга по результатам линтеров."""

from __future__ import annotations

import ast
import hashlib
import hmac
import json
import os
import random
from collections.abc import Sequence
from typing import Any, TypeVar

T = TypeVar("T")

# Пароль администратора берётся из переменной окружения, а не хранится в коде.
PASSWORD_ENV_VAR = "ADMIN_PASSWORD"  # noqa: S105  # nosec B105 - имя переменной, не пароль

MAX_DISCOUNT = 100


def calculate_discount(
    price: float | None,
    discount: float = 0,
    items: list[float] | None = None,
) -> float:
    """Считает цену со скидкой.

    Если передан ``items``, цена добавляется в этот список (прежнее поведение).
    """
    if price is None:
        return 0
    if discount < 0 or discount > MAX_DISCOUNT:
        raise ValueError("bad discount")
    if items is not None:
        items.append(price)
    return price - (price * discount / MAX_DISCOUNT)


def parse_config(path: str) -> dict[str, Any]:
    """Читает JSON-конфиг; при ошибке чтения или разбора возвращает пустой dict."""
    try:
        with open(path, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}
    return data


def authenticate(user: str, password: str) -> bool:
    """Проверяет пароль администратора (значение из переменной окружения).

    Параметр ``user`` зарезервирован под будущий поиск пользователей.
    """
    expected = os.environ.get(PASSWORD_ENV_VAR)
    if not expected:
        return False
    # Сравнение за постоянное время защищает от timing-атак.
    return hmac.compare_digest(password.encode(), expected.encode())


def get_user_input(prompt: str) -> Any:
    """Запрашивает ввод и безопасно разбирает его как литерал Python."""
    value = input(prompt)
    return ast.literal_eval(value)


def compute_hash(data: str | bytes) -> str:
    """Возвращает SHA-256 хэш строки или байтов."""
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()


def list_files(directory: str) -> list[str]:
    """Возвращает пути всех файлов в каталоге рекурсивно."""
    return [
        os.path.join(root, name)
        for root, _dirs, files in os.walk(directory)
        for name in files
    ]


def pick_random(items: Sequence[T]) -> T:
    """Выбирает случайный элемент (не для криптографии)."""
    return random.choice(items)  # noqa: S311  # nosec B311 - не криптографический контекст


def process(data: Sequence[T] | None) -> list[T]:
    """Возвращает только «истинные» элементы; для None или пустых данных — []."""
    if not data:
        return []
    return [x for x in data if x]


def long_function(a: float, b: float, c: float, d: float, e: float) -> float:
    """Суммирует пять чисел и печатает пояснение."""
    total = a + b + c + d + e
    print("The total value is calculated as the sum of all five input parameters")
    print(f"The total is {total}")
    return total
