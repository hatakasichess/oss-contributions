"""Show what a Windows code page does to UTF-8 task instructions.

For every non-ASCII instruction.md under a folder, answer two questions:

* read: what does the agent get if the file is decoded with the code page?
* read-only fix: if reading is fixed but a staged copy is still written with the
  code page, is that copy correct?

Usage: python code_page_effects.py TASKS_DIR [CODE_PAGE ...]
"""

import sys
from collections import Counter
from pathlib import Path

DEFAULT_CODE_PAGES = ["cp1251", "cp1252", "cp1254"]


def read_effect(data: bytes, code_page: str) -> str:
    """Result of reading a UTF-8 file with the code page."""
    try:
        text = data.decode(code_page)
    except UnicodeDecodeError:
        return "crash"
    return "same" if text == data.decode("utf-8") else "garbled"


def round_trip_effect(data: bytes, code_page: str) -> str:
    """Result of reading and then writing a copy, both with the code page."""
    try:
        copy = data.decode(code_page).encode(code_page)
    except UnicodeError:
        return "crash"
    return "same" if copy == data else "wrong bytes"


def read_only_fix_effect(data: bytes, code_page: str) -> str:
    """Result of reading as UTF-8 but still writing a copy with the code page."""
    try:
        copy = data.decode("utf-8").encode(code_page)
    except UnicodeEncodeError:
        return "crash"
    return "same" if copy == data else "wrong bytes"


def non_ascii_instructions(root: Path) -> list[bytes]:
    files = (path.read_bytes() for path in sorted(root.rglob("instruction.md")))
    return [data for data in files if not data.isascii()]


def main() -> None:
    root = Path(sys.argv[1])
    files = non_ascii_instructions(root)
    print(f"non-ASCII instructions: {len(files)}")
    for code_page in sys.argv[2:] or DEFAULT_CODE_PAGES:
        print(code_page)
        for label, effect in [
            ("read", read_effect),
            ("read and write", round_trip_effect),
            ("read-only fix", read_only_fix_effect),
        ]:
            counts = Counter(effect(data, code_page) for data in files)
            print(f"  {label}: {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()
