# oss-contributions

A log of my contributions to open-source projects, mainly tools for evaluating language models and coding agents.

**Status:** Two pull requests are open in Harbor: [harbor-framework/harbor#5076](https://github.com/harbor-framework/harbor/pull/5076) and [harbor-framework/harbor#5085](https://github.com/harbor-framework/harbor/pull/5085). One more fix is prepared but not submitted. Nothing has been merged yet.

## Work so far

| Project | Problem | State |
|---|---|---|
| [Harbor](harbor-utf8/README.md) | Task text is garbled on Windows | [pull request](https://github.com/harbor-framework/harbor/pull/5076) opened on 2026-12-29, under review, not merged |
| [Harbor rewardkit](harbor-rewardkit/README.md) | One broken file stops the grading | [pull request](https://github.com/harbor-framework/harbor/pull/5085) opened on 2026-12-30, not merged |
| [PyTorch](pytorch-rng-state/README.md) | `set_rng_state` crashes on a view | prepared, not submitted. I [asked](https://github.com/pytorch/pytorch/issues/207738#issuecomment-8199963672) for the label that a pull request needs |
| [promptfoo](promptfoo-meteor/README.md) | METEOR score changes with a line break | reproduced only, others have open pull requests |

[Issues I looked at](notes/candidates.md) and [contribution rules](notes/project-rules.md) show how I chose.

## Goals

- Each entry links to the issue and the pull request and gives its real state: open, merged or closed.

## Run the scripts

Python 3.13 and `pytest`:

```
cd harbor-utf8
python -m pytest
```

The pages above say what each of the other scripts needs.

## License

MIT, see [LICENSE](LICENSE).
