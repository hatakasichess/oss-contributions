# Harbor: task files read with the system encoding

**State:** the fix is in a [pull request](https://github.com/harbor-framework/harbor/pull/5076), opened on 2026-12-29. It is under review and not merged.

[Harbor](https://github.com/harbor-framework/harbor) runs coding agents on benchmarks such as Terminal-Bench. The code below is from commit `f507d64` (v0.32.0).

## The bug

`Path.read_text()` without `encoding=` uses the system encoding. On Linux and macOS this is normally UTF-8. On Windows it is usually an older code page, for example cp1251 or cp1252.

Harbor reads these files this way:

- `task.toml` and `instruction.md` (`src/harbor/models/task/task.py`)
- prompt templates (`src/harbor/utils/templating.py`)
- the simulated user's template and persona (`src/harbor/trial/simulated_user.py`)

A task with `Σ` in it reaches the agent as `ОЈ` on a cp1251 system. In most cases there is no error, so the score depends on the computer that ran the benchmark.

## Why fixing only the reads is wrong

Six agents (DeerFlow, Eve, LangGraph, OpenClaw, OpenHands SDK, Strands) write the instruction to a file, also with the system encoding. The two mistakes cancel out:

1. Read: bytes `CE A3` become the text `ОЈ`, which is wrong.
2. Write: the text `ОЈ` becomes bytes `CE A3`, which is right again.

If only step 1 is fixed, step 2 gets the real `Σ`. It does not exist in cp1251, so the write fails. Characters that do exist there, such as `—`, are written with the wrong bytes.

`task.toml` has the same link: `harbor init`, `harbor tasks update`, the compiler and the Terminal-Bench mapper write it, and many commands read it.

## Effect on real tasks

[Terminal-Bench](https://github.com/harbor-framework/terminal-bench) at commit `9b10a68` has 29 instructions with non-ASCII characters.

```
python code_page_effects.py path/to/terminal-bench
```

| Code page | Read | Read, then write a copy | Copy if only the read is fixed |
|---|---|---|---|
| cp1251 | 29 garbled | 29 correct | 12 crash, 17 wrong bytes |
| cp1252 | 28 garbled, 1 crash | 28 correct, 1 crash | 10 crash, 19 wrong bytes |
| cp1254 | 28 garbled, 1 crash | 28 correct, 1 crash | 10 crash, 19 wrong bytes |

So a fix for the reads alone would break all 29 tasks for the six agents.

[Terminal-Bench 2](https://github.com/harbor-framework/terminal-bench-2) at commit `2fd12b8` has 3 such instructions. With cp1251 all 3 are garbled. If only the read is fixed, 2 crash and 1 gets wrong bytes.

## Reproduction with Harbor's own code

`compare_task_text.py` loads every task with Harbor's `Task` class and compares the text with the file. It needs Harbor's dependencies.

```
python compare_task_text.py path/to/harbor/src path/to/terminal-bench
```

Harbor `f507d64` on Windows 11:

| System encoding | Same as file | Garbled | Not loaded |
|---|---|---|---|
| cp1251 | 188 | 28 | 1 |
| UTF-8 (`PYTHONUTF8=1`) | 216 | 0 | 1 |

The task that does not load is a template with an invalid name. It fails with both encodings.

## The fix

One rule: task files, prompt templates and the instruction file staged for an agent are always read and written as UTF-8.

- 37 source files changed, in three commits. The change adds `encoding="utf-8"` to the calls that read or write these files, plus line wrapping by the formatter.
- 23 new tests. They make cp1252 the default for `read_text` and `write_text`, so the Windows bug also shows on Linux.
- Harbor already does this in one place: `src/harbor/hosted/preflight.py` reads `task.toml` as UTF-8.

| Harbor code, cp1251 system | Same as file | Garbled | Not loaded |
|---|---|---|---|
| before the fix | 188 | 28 | 1 |
| after the fix | 216 | 0 | 1 |

### What the first version missed

An automated review in the pull request made three remarks. All three were real, and the second commit fixes them:

- The SciCode adapter writes an instruction with `—` in it. With the first commit, a task generated on a cp1252 system no longer loaded, because the loader now requires UTF-8. LLMSR-Bench and RefAV had the same problem. This was a regression from my change.
- The task viewer still read step instructions and file previews with the system encoding.
- `harbor check` and `harbor analyze` still read their prompts that way. Rubrics and `harbor exec` configs had the same problem.

The review then found a mistake in the second commit. A config saved on Windows with `harbor exec --print-config > file` no longer loaded if it had non-ASCII characters, because the shell output uses the system encoding. The third commit prints these characters as JSON escapes.

## Checks

The Windows test selection and the Linux runs below were done for the first commit. The second commit was checked on Windows with the related tests: 1813 passed, 68 skipped, 53 failed. The same 53 fail without the second commit. For the third commit, the `exec` tests were run: 160 passed, 1 skipped, 1 failed. The failing test is one of those 53.

### Windows

| Check | Result |
|---|---|
| New tests without the fix | 23 of 23 fail |
| New tests with the fix | 23 of 23 pass |
| Harbor's Windows test selection from its CI | 18961 passed, 787 skipped, 386 failed, 3 errors |
| The files with those failures, on the original code | the same 389 tests fail |
| `ruff check` and `ruff format --check` | clean |
| `ty check` | 103 diagnostics before and after |

365 of the 389 failures happen because this computer does not allow symbolic links. `litellm` was 1.92.2 instead of the locked 1.93.0, which has no ready Windows build.

### Linux

Docker with Python 3.13. GPU packages were left out.

| Check | Result |
|---|---|
| The files that failed on Windows, plus the new tests | 2317 passed, 303 skipped, 10 failed |
| The files with those 10 failures, with all optional packages, original code | 182 of 182 pass |
| The same files with the fix | 182 of 182 pass |

The 10 failures came from missing Mosaic and Snowflake packages in the first container.

## Limits

- No real agent run with a model was done.
- The full Linux test suite did not finish: Docker stopped responding during the run. Only the files listed above were checked on Linux.
- Two parts that the Windows run leaves out were not run: `test_full_task_mapping` and `test_agent_install_execution.py`.
- After the fix, a task file saved in an old Windows encoding with non-ASCII characters no longer loads until it is saved as UTF-8. TOML requires UTF-8, and such files already fail on a UTF-8 system.
- 53 other adapters still write `instruction.md` or `task.toml` with the system encoding. Tasks they generate on Windows may not load if the text has non-ASCII characters. The pull request says this.
- README files, job configs, agent configs and logs still use the system encoding.
