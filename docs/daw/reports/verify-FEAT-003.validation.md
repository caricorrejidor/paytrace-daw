```
/daw-verify-module docs/daw/reports/verify-FEAT-003.md — PASSED
────────────────────────────────────────────────────────────────
  ✅ F-VER-01: all 7 AC from the change carry a passing verdict
  ✅ F-VER-02: all 3 spec block(s) are accounted for
  ✅ F-VER-06: all 19 test(s) the spec promised are reported
  ✅ F-VER-03: line, branch, function coverage all measured from the coverage report and ≥ 80%
  ✅ F-VER-04: the report names sad-path testing
  ✅ F-VER-05: lint / type check reported and clean
  ✅ F-VER-07: every block (3) has a green receipt, fresh against the production files
  ✅ F-VER-08: measured from `coverage/lcov.info` (lcov): the change's lines 100% (126/126), total line 100%, branch 100%, function 100%, floor 80%, the merge base's total 100%
  👁  F-VER-07 and F-VER-08 rest on runs DAW made (`daw test green`); the other
      numbers are the report's. What else is checked is that the verdict is COMPLETE.
────────────────────────────────────────────────────────────────
Total: 8 passed, 0 failed, 0 warnings
Result: PASSED
```
