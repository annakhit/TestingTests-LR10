"""Юнит-тесты бизнес-логики (app.stats) — не требуют HTTP-сервера."""

from __future__ import annotations

import pytest

from app.stats import StatsError, describe, mean, median, mode, parse_numbers


class TestParseNumbers:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("1,2,3", [1.0, 2.0, 3.0]),
            ("1; 2; 3", [1.0, 2.0, 3.0]),
            (" 4.5 , -2 ,0 ", [4.5, -2.0, 0.0]),
            ("7", [7.0]),
            ("1,2,\n3", [1.0, 2.0, 3.0]),
        ],
    )
    def test_parses_valid_rows(self, raw: str, expected: list[float]) -> None:
        assert parse_numbers(raw) == expected

    @pytest.mark.parametrize("raw", ["", "   ", ",,", None])
    def test_rejects_empty_rows(self, raw: str | None) -> None:
        with pytest.raises(StatsError):
            parse_numbers(raw)

    @pytest.mark.parametrize("raw", ["1,два,3", "abc", "1,,x"])
    def test_rejects_non_numeric(self, raw: str) -> None:
        with pytest.raises(StatsError, match="не число"):
            parse_numbers(raw)


class TestMean:
    def test_positive(self) -> None:
        assert mean([1, 2, 3, 4]) == 2.5

    def test_single_value(self) -> None:
        assert mean([42]) == 42

    def test_negative_values(self) -> None:
        assert mean([-5, -1, 3]) == -1.0

    def test_empty_raises(self) -> None:
        with pytest.raises(StatsError):
            mean([])


class TestMedian:
    def test_odd_count(self) -> None:
        assert median([5, 1, 3]) == 3

    def test_even_count(self) -> None:
        assert median([1, 2, 3, 4]) == 2.5

    def test_already_sorted(self) -> None:
        assert median([1, 2, 3]) == 2

    def test_empty_raises(self) -> None:
        with pytest.raises(StatsError):
            median([])


class TestMode:
    def test_single_mode(self) -> None:
        assert mode([1, 2, 2, 3]) == 2

    def test_tie_returns_smallest(self) -> None:
        assert mode([3, 3, 1, 1, 2]) == 1

    def test_all_unique(self) -> None:
        assert mode([5, 6, 7]) == 5

    def test_empty_raises(self) -> None:
        with pytest.raises(StatsError):
            mode([])


class TestDescribe:
    def test_full_summary(self) -> None:
        result = describe("1, 2, 2, 5")
        assert result == {
            "count": 4,
            "min": 1.0,
            "max": 5.0,
            "sum": 10.0,
            "mean": 2.5,
            "median": 2.0,
            "mode": 2.0,
        }

    def test_mean_is_rounded(self) -> None:
        assert describe("1,2,2")["mean"] == 1.6667

    def test_propagates_stats_error(self) -> None:
        with pytest.raises(StatsError):
            describe("nope")
