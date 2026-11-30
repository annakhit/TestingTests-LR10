"""Бизнес-логика сервиса: разбор числового ряда и описательная статистика.

Модуль вынесен отдельно от FastAPI, чтобы его можно было покрыть
быстрыми юнит-тестами без поднятия HTTP-сервера.
"""

from __future__ import annotations

from collections import Counter


class StatsError(ValueError):
    """Ошибка входных данных: пустой ряд или нечисловое значение."""


def parse_numbers(raw: str) -> list[float]:
    """Разобрать строку вида "1, 2.5; 3" в список чисел.

    Разделителями считаются запятая, точка с запятой и пробелы.
    Пустая строка и мусорные значения приводят к StatsError.
    """
    if raw is None:
        raise StatsError("values не передан")
    cleaned = raw.replace(";", ",").replace("\n", ",").strip()
    if not cleaned:
        raise StatsError("пустой список значений")

    result: list[float] = []
    for token in cleaned.split(","):
        token = token.strip()
        if not token:
            continue
        try:
            result.append(float(token))
        except ValueError as exc:
            raise StatsError(f"не число: {token!r}") from exc

    if not result:
        raise StatsError("пустой список значений")
    return result


def mean(values: list[float]) -> float:
    """Среднее арифметическое."""
    if not values:
        raise StatsError("пустой список значений")
    return sum(values) / len(values)


def median(values: list[float]) -> float:
    """Медиана (для чётного количества — среднее двух центральных)."""
    if not values:
        raise StatsError("пустой список значений")
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def mode(values: list[float]) -> float:
    """Мода; при равенстве частот возвращается наименьшее значение."""
    if not values:
        raise StatsError("пустой список значений")
    counts = Counter(values)
    best = max(counts.values())
    return min(value for value, count in counts.items() if count == best)


def describe(raw: str) -> dict[str, float | int]:
    """Полная сводка по строке значений."""
    values = parse_numbers(raw)
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "sum": sum(values),
        "mean": round(mean(values), 4),
        "median": median(values),
        "mode": mode(values),
    }
