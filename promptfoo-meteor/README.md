# promptfoo: METEOR score changes with a line break

**State:** reproduced only. I did not submit anything, because other people already have open pull requests for it.

[promptfoo](https://github.com/promptfoo/promptfoo) splits text on whitespace in `src/assertions/meteor.ts` without trimming it first. A line break at the end adds an empty word, and the score drops. The default threshold is 0.5, so a short correct answer can fail.

| Output | Reference | Result |
|---|---|---|
| `"Paris"` | `"Paris"` | pass, 0.5000 |
| `"Paris\n"` | `"Paris"` | fail, 0.4545 |
| `"Paris"` | `"Paris\n"` | fail, 0.2632 |
| `"The cat sat on the mat"` | the same | pass, 0.9977 |
| `"The cat sat on the mat\n"` | the same without the line break | pass, 0.9813 |
| `""` | `"Paris"` | error: Invalid inputs |

Longer answers lose little. Short answers are affected most.

## How it was run

- `meteor.ts` from promptfoo commit `15b41af`, Node 24.14.0, `natural` 8.2.6.
- The scoring code is unchanged. Import paths got a `.ts` ending so that Node can load the file alone, and two helper modules (`invariant` and `optionalPackage`) were replaced with short stand-ins.

## Existing pull requests

Open on 2026-12-29:

- https://github.com/promptfoo/promptfoo/pull/10230 trims whitespace before splitting
- https://github.com/promptfoo/promptfoo/pull/9759 scores empty output as zero
