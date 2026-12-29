"""Restore a random state from a tensor that is a view. Each case runs in its own process, because it can crash."""

import subprocess
import sys

SETUP = "import torch; torch.manual_seed(0); s = torch.get_rng_state(); want = torch.rand(5)\n"
CHECK = "\ntorch.set_rng_state(v); print('restored' if torch.equal(torch.rand(5), want) else 'wrong numbers')"
CASES = {
    "the state itself": "v = s",
    "a copy of a row of two states": "v = torch.stack([s, s])[1].clone()",
    "a row of two states": "v = torch.stack([s, s])[1]",
    "a view that starts at byte 1": "v = torch.cat([torch.zeros(1, dtype=torch.uint8), s])[1:]",
}


def run(code: str) -> str:
    result = subprocess.run([sys.executable, "-c", SETUP + code + CHECK], capture_output=True, text=True)
    if result.returncode < 0:
        return f"process killed by signal {-result.returncode}"
    return (result.stdout or result.stderr).strip().splitlines()[-1]


if __name__ == "__main__":
    import torch

    print("torch", torch.__version__)
    for name, code in CASES.items():
        print(f"{name:32}{run(code)}")
