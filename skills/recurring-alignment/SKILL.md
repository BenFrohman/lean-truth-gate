---
name: recurring-alignment
description: >-
  Use in long agent sessions on a formalization to detect conversation drift from the user's goals, rules and
  decisions, and to produce a short realignment note. Pointer to the separate RecurringAlignment tool.
---
<!--
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman
-->
# RecurringAlignment (pointer)

[RecurringAlignment](https://github.com/BenFrohman/RecurringAlignment) (MIT,
DOI [10.5281/zenodo.23867097](https://doi.org/10.5281/zenodo.23867097)) scores each assistant turn for
drift from an anchor (goals, constraints, persona, decisions) and writes a compact realignment note to paste
back into the same chat. It runs offline with no API keys. No RecurringAlignment code is vendored here.

Use it next to lean-truth-gate when a long session starts to drift from the standing rules (for example
"never skip a sorry" or "halt and ask on mismatch"). Put those rules in the RecurringAlignment anchor.

Its repository also contains an older in-tree `packages/pipelinehalt` snapshot. Use the standalone
[PipelineHalt](https://github.com/BenFrohman/PipelineHalt) repository instead; lean-truth-gate does.
