# Related tools (composed, not forked)

| Tool | What it adds | How lean-truth-gate uses it |
|---|---|---|
| [PipelineHalt](https://github.com/BenFrohman/PipelineHalt) (Apache-2.0, DOI 10.5281/zenodo.23927310) | paper↔Lean claim alignment with HALT-and-ask questions; the Truth Gate lock, observation pass, in-build `#eval` audit and `truth-gate check` | checked out **public, at a pinned commit, without a token** by `truth-gate.yml` and `pipelinehalt.yml`; its `verify-lock.sh` and lock schema are vendored |
| [titan-audit](https://github.com/BenFrohman/titan-audit) (Apache-2.0, DOI 10.5281/zenodo.24293479; whitepaper 10.5281/zenodo.23630648) | specification-gaming and semantic-vacuity heuristics; signed reports; `lean-kernel-gate` | optional extra job: `uses: BenFrohman/titan-audit@v1.2.0` ([skill](../skills/titan-audit/SKILL.md)); signing keys stay with that project |
| [RecurringAlignment](https://github.com/BenFrohman/RecurringAlignment) (MIT, DOI 10.5281/zenodo.23867097) | offline loop that feeds an agent's own drift back into the same chat | referenced from [skills/recurring-alignment](../skills/recurring-alignment/SKILL.md); no code vendored |
| [lean4checker](https://github.com/leanprover/lean4checker) / Lean's `leanchecker` | independent kernel replay of `.olean` files | `scripts/kernel/leanchecker_exact.sh` in the kernel-certificate gate |

Version note: PipelineHalt's CITATION.cff lists 0.4.1 with DOI 10.5281/zenodo.23927310, while its README badge
shows 10.5281/zenodo.23927311 (a version DOI vs. the concept DOI, to be confirmed by the author).
