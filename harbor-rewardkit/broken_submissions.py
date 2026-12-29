"""Run rewardkit on small broken submissions and show whether it still writes a reward.

Every case has two criteria: one that meets the broken submission and `file_exists("ok.txt")`, which always passes.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

PYTHON = sys.executable
PRINT_BYTES = "import sys; sys.stdout.buffer.write(b'answer: 42 \\xff')"
DEEP_JSON = b"[" * 200_000
# A 10x10 GIF whose header says 65535x65535.
HUGE_GIF = b"GIF89a" + b"\xff" * 4 + b"\x80\x00\x00" + b"\x00" * 6 + b"\x2c" + b"\x00" * 4 + b"\x0a\x00\x0a\x00\x00;"

# name: (files left by the agent, criterion)
CASES = {
    "valid submission": ({"main.py": b"print(42)"}, f'command_succeeds("{PYTHON} main.py")'),
    "output is not UTF-8": ({"main.py": PRINT_BYTES.encode()}, f'command_succeeds("{PYTHON} main.py")'),
    "folder for cwd is missing": ({}, 'command_succeeds("true", cwd="project")'),
    "trajectory is a list": ({"t.json": b"[]"}, 'trajectory_turn_count(5, path="{workspace}/t.json")'),
    "image header is too large": ({"a.gif": HUGE_GIF}, 'image_size_equals("a.gif", 10, 10)'),
    "JSON is nested too deeply": ({"a.json": DEEP_JSON}, 'json_key_equals("a.json", "key", 1)'),
}


def run(files: dict[str, bytes], criterion: str) -> str:
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        workspace, tests, output = root / "app", root / "tests", root / "reward.json"
        workspace.mkdir()
        tests.mkdir()
        for path, content in {"ok.txt": b"", **files}.items():
            (workspace / path).write_bytes(content)
        criterion = criterion.replace("{workspace}", str(workspace))
        (tests / "checks.py").write_text(f'import rewardkit as rk\nrk.{criterion}\nrk.file_exists("ok.txt")\n')
        command = [PYTHON, "-m", "rewardkit", str(tests), "--workspace", str(workspace), "--output", str(output)]
        result = subprocess.run(command, capture_output=True, text=True, errors="replace")
        if output.exists():
            return f"reward {json.loads(output.read_text())}"
        reason = [line for line in result.stderr.splitlines() if "failed: " in line][-1]
        return "no reward file: " + reason.rsplit("failed: ", 1)[1][:70]


if __name__ == "__main__":
    for name, case in CASES.items():
        print(f"{name:28}{run(*case)}")
