```
/daw-validate-spec docs/daw/specs/spec-FEAT-003.md — PASSED
────────────────────────────────────────────────────────────────
  ✅ F-SPEC-01: all 3 FR from the change are referenced by a block
  ✅ F-SPEC-02: all 7 AC from the change are named by at least one test
  ✅ F-SPEC-03: all 3 NFR carry a technical strategy
  ·  3 block(s) found
  ✅ F-SPEC-04: every block lists the files it creates or modifies
  ✅ F-SPEC-05: every block has a verifiable completion criterion
  ✅ F-SPEC-06: every block lists at least one required test
  ✅ F-SPEC-07: every endpoint carries a complete contract
  ✅ F-SPEC-08: every schema declares its constraints
  ✅ F-SPEC-09: every block taking input documents its validation
  ✅ F-SPEC-10: every block documents its error handling
  ✅ F-SPEC-16: every documented error is named by a test
  ✅ F-SPEC-11: dependencies between blocks are declared
  ⚠️ W-SPEC-02: large block, consider splitting: Block 1 (Linters y verificación de tipos) (8 files, 346 words), Block 2 (Un comando para las dos suites) (5 files, 783 words), Block 3 (Workflow y documentación) (5 files, 647 words)
  ⚠️ W-SPEC-03: schema changes with no rollback or reverse-migration consideration
  ✅ F-SPEC-OS-01: the spec names one OpenSpec change, openspec/changes/feat-003-ci-github-actions, and it has its proposal.md
  ✅ F-SPEC-OS-02: the spec writes only the how: no requirement or scenario, and no line of the change's proposal or specs
  👁  F-SPEC-12 (contradicts the PRD) and F-SPEC-13 (terminology diverging from
      the PRD) are MANUAL: judge them and say so explicitly in your report.
  ✅ F-SPEC-LOOP: 2 loop(s) since a human decided, under the ceiling of 3; 2 in total for this document
────────────────────────────────────────────────────────────────
Total: 15 passed, 0 failed, 2 warnings
Result: PASSED
```
