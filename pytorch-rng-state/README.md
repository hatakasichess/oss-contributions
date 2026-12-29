# PyTorch: set_rng_state crashes on a view

**State:** the fix is prepared on a local branch and is **not submitted**. The bug is known: https://github.com/pytorch/pytorch/issues/207738, opened by another person on 2026-12-03. On 2026-12-29 the issue was open and nobody was assigned.

## The bug

`torch.set_rng_state` restores a saved random state. If the state is a part of a larger tensor, for example one row of several stacked states, the process can crash. It worked in 2.8.0 and is broken since 2.9.0, according to the issue.

The cause is in `CPUGeneratorImpl::set_state`. The start of the view is counted in bytes, but the code adds it to a pointer to a structure of 5056 bytes. So it reads 5056 times too far.

## Reproduction

```
python stacked_state.py
```

| State | torch 2.16.0 | With the fix |
|---|---|---|
| the state itself | restored | restored |
| a copy of a row of two states | restored | restored |
| a row of two states | killed by signal 11 | restored |
| a view that starts at byte 1 | `Invalid mt19937 state` | restored |

Until this is fixed, `state.clone()` before the call avoids the problem.

## The fix

The bytes are copied into a local structure through a byte pointer. The CUDA, MPS and XPU generators already read the state in this way. A code search found no other place in the repository with the same mistake.

## Checks

I did not build PyTorch. I compiled the changed file from `main` (`6a177fb`) against the headers of the 2.16.0 package and loaded it in place of the original function. The unchanged file, compiled in the same way, still has the bug.

- The new test in `test/test_torch.py` fails with the old code and passes with the new one.
- The whole file `test_torch.py` on the CPU: 17 tests fail with the fix. Without it the same 17 and the new test fail. The tests are from `main` and the package is older, so some failures are expected.

Not checked: a full build, and PyTorch's own lint command.

## Why it is not submitted

PyTorch closes a pull request automatically if its issue does not have the label `actionable`. This issue did not have it on 2026-12-30, so I [asked for it](https://github.com/pytorch/pytorch/issues/207738#issuecomment-8199963672) on that day. A contributor agreement (CLA) must also be signed.
