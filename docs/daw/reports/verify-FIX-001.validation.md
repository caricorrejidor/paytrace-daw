```
/daw-verify-module docs/daw/reports/verify-FIX-001.md — PASSED
────────────────────────────────────────────────────────────────
  ✅ F-VER-01: tier FIX: no PRD for this ticket — the fix-plan's steps and tests are the contract
  ✅ F-VER-02: all 4 fix-plan step(s) are done
  ✅ F-VER-06: all 6 test(s) the fix-plan promised are reported
  ✅ F-VER-03: line, branch, function coverage all stated and ≥ 80% (the report's numbers: reported by the model, not measured)
  ✅ F-VER-04: the report names sad-path testing
  ✅ F-VER-05: lint / type check reported and clean
  ⚠️ F-VER-07: `tests.local.command` is not set, so DAW ran no test of this ticket: the tests are not proven
  ⚠️ F-VER-08: `tests.coverage` is not set: coverage is the model's report, not measured
  👁  F-VER-07 and F-VER-08 rest on runs DAW made (`daw test green`); the other
      numbers are the report's. What else is checked is that the verdict is COMPLETE.
────────────────────────────────────────────────────────────────
Total: 6 passed, 0 failed, 2 warnings
Result: PASSED
```
