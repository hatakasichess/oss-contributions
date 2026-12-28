# Harbor: task files read with the system encoding

**State:** a fix was prepared and tested locally. It was not submitted to Harbor and is not merged.

[Harbor](https://github.com/harbor-framework/harbor) runs coding agents on benchmarks such as Terminal-Bench. The code below is from commit `f507d64` (v0.32.0).

## The bug

`Path.read_text()` without `encoding=` uses the system encoding. On Linux and macOS this is normally UTF-8. On Windows it is usually an older code page, for example cp1251 or cp1252.

Harbor reads these files this way:

- `task.toml` and `instruction.md` (`src/harbor/models/task/task.py`)
- prompt templates (`src/harbor/utils/templating.py`)
- the simulated user's template and persona (`src/harbor/trial/simulated_user.py`)

A task with `Σ` in it reaches the agent as `ОЈ` on a cp1251 system. In most cases there is no error, so the score depends on the computer that ran the benchmark.
