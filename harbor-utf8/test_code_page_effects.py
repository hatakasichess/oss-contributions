import pytest
from code_page_effects import (
    non_ascii_instructions,
    read_effect,
    read_only_fix_effect,
    round_trip_effect,
)


def test_ascii_text_is_never_affected():
    data = b"Fix the failing test."
    assert read_effect(data, "cp1251") == "same"
    assert round_trip_effect(data, "cp1251") == "same"
    assert read_only_fix_effect(data, "cp1251") == "same"


@pytest.mark.parametrize("text", ["café", "a — b", "Σ P(i)"])
def test_reading_garbles_but_the_round_trip_restores_the_bytes(text):
    data = text.encode("utf-8")
    assert read_effect(data, "cp1251") == "garbled"
    assert round_trip_effect(data, "cp1251") == "same"


def test_read_only_fix_breaks_the_staged_copy():
    # The dash exists in cp1251, so the copy is written with the wrong bytes.
    assert read_only_fix_effect("a — b".encode(), "cp1251") == "wrong bytes"
    # Sigma does not exist in cp1251, so the write fails.
    assert read_only_fix_effect("Σ".encode(), "cp1251") == "crash"


def test_undefined_byte_in_the_code_page_is_a_crash():
    # U+00CD is C3 8D in UTF-8, and 8D is undefined in cp1252.
    assert read_effect("Í".encode(), "cp1252") == "crash"
    assert round_trip_effect("Í".encode(), "cp1252") == "crash"


def test_only_non_ascii_instructions_are_collected(tmp_path):
    for name, text in {"a": "plain", "b": "café"}.items():
        (tmp_path / name).mkdir()
        (tmp_path / name / "instruction.md").write_text(text, encoding="utf-8")
    (tmp_path / "b" / "notes.md").write_text("Σ", encoding="utf-8")
    assert non_ascii_instructions(tmp_path) == ["café".encode()]
