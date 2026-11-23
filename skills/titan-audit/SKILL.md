---
name: titan-audit
description: Audit a Lean 4 project (build, axioms, sorry scan, vacuity heuristics, tree hash) and emit a signed JSON/Markdown report.
---
# titan-audit skill
(Copied from BenFrohman/titan-audit@4b4af1e9e215 agent-skills/titan-audit/SKILL.md; paths generalized.)

In CI, use the Marketplace Action next to the lean-truth-gate gates; do not fork it:
`uses: BenFrohman/titan-audit@v1.2.0` (see that repository's examples/github-workflow.yml). Leave
`signing-key-path` empty so the action signs with an ephemeral key.

Locally, from a clone of https://github.com/BenFrohman/titan-audit:
1. `python3 -m titan_audit <project> --out-dir <project>/../reports` (add `--no-build` if already built)
2. `python3 -m titan_audit verify <reports>/report.json`
3. Summarize: verdict, theorem/clean counts, nonstandard axioms, in-build forbidden tokens, vacuity flags.
Never print, copy or commit a private key (`*.pem`). Never describe PASS as proof that a statement is
meaningful or that an open problem is solved.

<!--
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman (ORCID: 0009-0006-7068-3718)
DOI: 10.5281/zenodo.23630648
-->
