"""Тесты, фиксирующие поведение модуля после рефакторинга."""

import hashlib
from pathlib import Path

import pytest

from src.legacy_module import (
    authenticate,
    calculate_discount,
    compute_hash,
    list_files,
    parse_config,
    process,
)


def test_calculate_discount_basic() -> None:
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_none_price() -> None:
    assert calculate_discount(None) == 0


def test_calculate_discount_does_not_share_state() -> None:
    first: list[float] = []
    calculate_discount(10, items=first)
    assert first == [10]
    assert calculate_discount(10) == pytest.approx(10.0)


def test_calculate_discount_bad_discount() -> None:
    with pytest.raises(ValueError, match="bad discount"):
        calculate_discount(10, 150)


def test_compute_hash_str() -> None:
    assert compute_hash("abc") == hashlib.sha256(b"abc").hexdigest()


def test_compute_hash_bytes() -> None:
    assert compute_hash(b"abc") == compute_hash("abc")


def test_process_empty() -> None:
    assert process([]) == []


def test_process_none() -> None:
    assert process(None) == []


def test_process_filters_falsy() -> None:
    assert process([0, 1, "", "a"]) == [1, "a"]


def test_parse_config_missing_file(tmp_path: Path) -> None:
    assert parse_config(str(tmp_path / "nope.json")) == {}


def test_parse_config_valid(tmp_path: Path) -> None:
    cfg = tmp_path / "cfg.json"
    cfg.write_text('{"a": 1}', encoding="utf-8")
    assert parse_config(str(cfg)) == {"a": 1}


def test_parse_config_broken_json(tmp_path: Path) -> None:
    cfg = tmp_path / "cfg.json"
    cfg.write_text("{not json", encoding="utf-8")
    assert parse_config(str(cfg)) == {}


def test_authenticate_uses_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_PASSWORD", "s3cret")
    assert authenticate("admin", "s3cret")
    assert not authenticate("admin", "wrong")


def test_authenticate_without_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    assert not authenticate("admin", "anything")


def test_list_files(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "sub" / "b.txt").write_text("b", encoding="utf-8")
    found = sorted(Path(p).name for p in list_files(str(tmp_path)))
    assert found == ["a.txt", "b.txt"]
