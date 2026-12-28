# oss-contributions

A log of my contributions to open-source projects, mainly tools for evaluating language models and coding agents.

**Status:** No contributions have been submitted or merged yet. One fix, for Harbor, was prepared and tested locally. It was not submitted to Harbor.

## Work so far

| Project | Problem | State |
|---|---|---|
| [Harbor](harbor-utf8/README.md) | Task text is garbled on Windows | fix prepared and tested locally, not submitted, not merged |
| [promptfoo](promptfoo-meteor/README.md) | METEOR score changes with a line break | reproduced only, others have open pull requests |

[Issues I looked at](notes/candidates.md) and [contribution rules](notes/project-rules.md) show how I chose.

## Goals

- Each entry links to the issue and the pull request and gives its real state: open, merged or closed.
- Each entry says what I did myself and where I used coding agents.

## Run the scripts

Python 3.13 and `pytest`:

```
cd harbor-utf8
python -m pytest
```

The pages above say what each of the other scripts needs.

## License

MIT, see [LICENSE](LICENSE).
