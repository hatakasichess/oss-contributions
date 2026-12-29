# Harbor rewardkit: one broken file stops the grading

**State:** the fix is in a [pull request](https://github.com/harbor-framework/harbor/pull/5085), opened on 2026-12-30. It is not merged.

`rewardkit` is Harbor's package for grading the work of a coding agent. The code below is from commit `421c5f1` (rewardkit 0.2.4).

## The bug

If a criterion raises an exception, the whole run stops and no reward file is written. So a bad file from the agent should give 0 for one criterion, not an error. The maintainers fixed this for text files and documents in https://github.com/harbor-framework/harbor/pull/4024. Other built-in criteria still raise:

| Criteria | What the agent left | Exception |
|---|---|---|
| four `command_*` criteria | a program that prints bytes that are not UTF-8 | `UnicodeDecodeError` |
| four `command_*` criteria | no folder with the name in `cwd` | `FileNotFoundError` |
| three `trajectory_*` criteria | a trajectory that is not UTF-8 or has another shape | `UnicodeDecodeError`, `AttributeError`, `TypeError` |
| `image_similarity`, `image_size_equals` | an image whose header gives a huge size | `DecompressionBombError` |
| `image_similarity` | a PNG with a wrong chunk length | `SyntaxError` |
| `json_key_equals`, `json_path_equals`, `trajectory_*` | JSON that is nested too deeply | `RecursionError` |
| `sqlite_query_equals` | a damaged database | `UnicodeDecodeError` |

I found the first row by reading the code. For the rest I called the built-in criteria with broken files, including 10,500 randomly damaged images and databases. CSV and xlsx are left out because https://github.com/harbor-framework/harbor/pull/4160 (open) covers them.

## Reproduction

`broken_submissions.py` runs rewardkit on six small submissions. Each has a second criterion that always passes. It needs Linux:

```
docker run --rm -v "$PWD:/w" python:3.13-slim sh -c "pip install -q harbor-rewardkit==0.2.4 Pillow && python /w/broken_submissions.py"
```

| Submission | rewardkit 0.2.4 | With the fix |
|---|---|---|
| valid submission | 1.0 | 1.0 |
| output is not UTF-8 | no reward file | 1.0 |
| folder for `cwd` is missing | no reward file | 0.5 |
| trajectory is a list | no reward file | 0.5 |
| image header is too large | no reward file | 0.5 |
| JSON is nested too deeply | no reward file | 0.5 |

## The fix

- Bytes that cannot be decoded in the output of a command are replaced. The exit code and the readable part still count.
- In all other cases the criterion gives 0.
- Seven source files change, 36 lines added and 10 removed.

## Checks

- 21 new tests. 20 of them fail without the fix, and all pass with it. The last one checks that a valid trajectory is still accepted.
- The unit tests of rewardkit in a Linux container: 1139 pass and 20 fail. The same 20 fail without the fix. I did not look for the cause of each one.
- After the fix, the same run with broken files gives no exception.
- `ruff` is clean, and `ty` reports the same number of diagnostics as before (32).

Not checked: the sandbox tests of rewardkit, and a full Harbor run with an agent.
