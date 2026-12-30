```
/daw-verify-module docs/daw/reports/verify-FEAT-004.md — PASSED
────────────────────────────────────────────────────────────────
  ✅ F-VER-01: all 11 AC from the change carry a passing verdict
  ✅ F-VER-02: all 2 spec block(s) are accounted for
  ✅ F-VER-06: all 21 test(s) the spec promised are reported
  ✅ F-VER-03: line, branch, function coverage all measured from the coverage report and ≥ 80%
  ✅ F-VER-04: the report names sad-path testing
  ✅ F-VER-05: lint / type check reported and clean
  ✅ F-VER-07: every block (2) has a green receipt, fresh against the production files
  ⚠️ F-VER-08: the merge base was not measured (`uv` exited 127: the command could not start (Using CPython 3.12.16
Creating virtual environment at: .venv
warning: Failed to hardlink files; falling back to full copy. This may lead to degraded performance.
         If the cache and target direc)): only the floor on the change is judged
  ✅ F-VER-08: measured from `coverage/lcov.info` (lcov): the change's lines 100% (53/53), total line 100%, branch 100%, function 100%, floor 80%
  👁  F-VER-07 and F-VER-08 rest on runs DAW made (`daw test green`); the other
      numbers are the report's. What else is checked is that the verdict is COMPLETE.
────────────────────────────────────────────────────────────────
Total: 8 passed, 0 failed, 1 warnings
Result: PASSED
```
