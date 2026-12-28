# Issues I looked at

Checked on 2026-12-28, states refreshed on 2026-12-29. "Reproduced" means the code was run. "Read" means only the code or the discussion was read. I did not post anything in these projects.

## OpenHands benchmarks: errored instances missing from reports

https://github.com/OpenHands/benchmarks/issues/791 (open)

- Reproduced with `write_report` from the SWE-bench Pro part. Four instances were run and one failed during inference. The report shows 3 instances and 0 errors instead of 4 and 1.
- Effect: the solve rate looks higher than it is.
- Not taken: two people have offered to do it, and a similar fix for another benchmark was closed without a merge (https://github.com/OpenHands/benchmarks/pull/772).

## OpenHands benchmarks: a function that only calls itself is marked resolved

https://github.com/OpenHands/benchmarks/issues/795 (open)

- Read, not run. The person who reported it offers the fix, so it is theirs to do.

## Harbor: Docker allows extra swap above the memory limit

https://github.com/harbor-framework/harbor/issues/5054 (open)

- Read, not run. The maintainers have not said which behaviour they want, so a pull request would be a guess.

## Harbor: judge response with `<think>` or several JSON objects

https://github.com/harbor-framework/harbor/issues/4862 (open)

- Read. The parser takes the first code fence, or everything from the first `{` to the last `}`. Extra text or a second object can break it.
- Not taken: the expected format is undecided, and https://github.com/harbor-framework/harbor/pull/4240 changes the same area.

## Inspect AI: scoring a multiple-choice log again marks answers incorrect

https://github.com/UKGovernmentBEIS/inspect_ai/issues/6877 (open)

- Read, not run. One pull request was closed without a merge (https://github.com/UKGovernmentBEIS/inspect_ai/pull/6887), and the design is still under discussion.
