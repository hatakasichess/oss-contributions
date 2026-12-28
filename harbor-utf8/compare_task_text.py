"""Load tasks with Harbor's own Task class and compare the text with the files.

Usage: python compare_task_text.py HARBOR_SRC TASKS_DIR

Run it with Harbor's dependencies installed. HARBOR_SRC is the src folder of the
Harbor checkout to test. The result depends on the system locale, so the script
prints it. Set PYTHONUTF8=1 to see the result on a UTF-8 system.
"""

import locale
import sys
from pathlib import Path


def first_difference(got: str, want: str, before: int = 25, after: int = 15):
    end = min(len(got), len(want))
    at = next((i for i in range(end) if got[i] != want[i]), end)
    window = slice(max(0, at - before), at + after)
    return want[window], got[window]


def main() -> None:
    harbor_src, tasks_dir = map(Path, sys.argv[1:3])
    sys.path.insert(0, str(harbor_src))
    sys.stdout.reconfigure(encoding="utf-8")

    from harbor.models.task.task import Task, strip_canary

    print("locale:", locale.getpreferredencoding(False))
    same, garbled, failed = 0, [], []
    for path in sorted(tasks_dir.rglob("instruction.md")):
        if not (path.parent / "task.toml").exists():
            continue
        try:
            got = Task(path.parent, disable_verification=True).instruction
        except Exception as error:
            failed.append((path.parent.name, type(error).__name__))
            continue
        want = strip_canary(path.read_text(encoding="utf-8"))
        if got == want:
            same += 1
        else:
            garbled.append((path.parent.name, *first_difference(got, want)))

    print(f"same as file: {same}, garbled: {len(garbled)}, not loaded: {len(failed)}")
    for name, error in failed:
        print(f"not loaded: {name} ({error})")
    if garbled:
        name, want, got = garbled[0]
        print(f"example: {name}\n  file:  {want!r}\n  agent: {got!r}")


if __name__ == "__main__":
    main()
