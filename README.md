# lean-truth-gate

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23927311.svg)](https://doi.org/10.5281/zenodo.23927311)

Reusable CI gates and agent skills that bind what a paper claims to what the Lean 4 kernel actually checked.
They're meant for people and AI agents doing formalization work.

Author: Benjamin Stanley Frohman ([ORCID 0009-0006-7068-3718](https://orcid.org/0009-0006-7068-3718)) ·
License: Apache-2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)) · Cite: [CITATION.cff](CITATION.cff)

> Status: 0.1.0, assembled from the author's working CI, including the imported final four-way sort
> gate ([docs/FOUR-SORT.md](docs/FOUR-SORT.md)).

## What it does

A formalization can go wrong without any proof failing. A `sorry` gets skipped, a hypothesis quietly
disappears, or the paper keeps saying "proved" after the Lean statement changed. A gate can also "pass"
because it never ran. lean-truth-gate runs seven gates in a fixed order. Each runs only if the previous
one passed, and any red gate is a **halt**: the pipeline stops and reports the exact issue to a human.

| # | Gate (reusable workflow) | What fails it |
|---|---|---|
| 1 | [`lean-header`](.github/workflows/lean-header.yml) | a Lean file without the copyright block before its imports, or without a `/-!` docstring after them |
| 2 | [`no-skip`](.github/workflows/no-skip.yml) | any construct that lets a check pass over something: inverted grep, exclusion or skip lists, draft carve-outs, `continue-on-error`, a failure swallowed by an always-true alternative, a disabled step, a check that did not run exiting 0, a hand-written root list, an unbuilt `lean_lib` |
| 3 | [`certify`](.github/workflows/certify.yml) | `lake build` from the **committed** `lake-manifest.json` failing; `sorry`/`admit`/`native_decide`/`axiom` anywhere; any `#print axioms` line other than `propext`, `Classical.choice`, `Quot.sound` |
| 4 | [`kernel-certificate`](.github/workflows/kernel-certificate.yml) | an uncovered `.lean` file; a theorem with a nonstandard axiom (`collectAxioms` over every theorem built); a module failing external kernel replay; no checker available |
| 5 | [`truth-gate`](.github/workflows/truth-gate.yml) | the certificate not inhabiting the author-approved, locked `paper_claim`: alias or `Iff.rfl` correspondence, paper hash or quote drift, edited lock, stale base; reported in four failure classes |
| 6 | [`pipelinehalt`](.github/workflows/pipelinehalt.yml) | paper claims SILENT, NARROWER, CONDITIONAL or AMBIGUOUS against the Lean statements; open questions are a HALT for the author |
| 7 | [`four-sort`](.github/workflows/four-sort.yml) (final) | a paper claim that is not PROVED, EXTERNAL or NOT-CLAIMED: wrongly retracted, overclaimed, worded differently from the Lean statement, or missing a recorded alignment |

[`lean-truth-gate.yml`](.github/workflows/lean-truth-gate.yml) chains all seven. Details are in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Plug it in

In your Lean repository, copy [templates/consumer-workflows/lean-truth-gate.yml](templates/consumer-workflows/lean-truth-gate.yml)
to `.github/workflows/` and pin one lean-truth-gate commit SHA:

```yaml
jobs:
  lean-truth-gate:
    uses: BenFrohman/lean-truth-gate/.github/workflows/lean-truth-gate.yml@<commit-sha>
    with:
      author: "Your Name"
      axiom-audit: AxiomAudit.lean
```

Your repository keeps its own `lean-toolchain`, `lake-manifest.json`, `Semantics.lean`, lock, paper and
`AxiomAudit.lean`. The gates install elan, use **your** toolchain pin and **your** manifest, and fetch
Mathlib oleans with `lake exe cache get`. They never rebuild Mathlib or clear a cache. The helper scripts
always come from the same lean-truth-gate commit as the workflow you pinned (GitHub's `$/` self-reference).

[examples/minimal-consumer](examples/minimal-consumer) is a complete consumer with no Mathlib. This
repository's own [self-test](.github/workflows/self-test.yml) runs the gates against it.

## For agents

Grok chats, Grok Bot and CLI agents: start with [AGENTS.md](AGENTS.md) and
[skills/lean-truth-gate/SKILL.md](skills/lean-truth-gate/SKILL.md). The short version:

* **Observe first, change nothing.** Run `#check intended_correspondence`, `#print paper_claim` and
  `#print formal_claim` before touching an obligation.
* **A red gate is a halt.** State the exact mismatch and ask the human. Never weaken or cloak a
  statement, never redefine `paper_claim`, never edit the lock, and never skip a `sorry` line to reach
  "0 sorry".
* **Honest scope.** The kernel certifies that a proof inhabits the locked proposition. Whether the
  transcription is faithful needs the author. These tools cannot recover intent the paper never wrote
  down. Never claim an open problem is solved.

## What is in here

```text
.github/workflows/   reusable gates (workflow_call) + the chained pipeline + this repo's self-test
actions/setup/       internal composite action: exposes scripts/ at the pinned commit, installs elan
scripts/             gate scripts (header, no-skip, coverage, sorry scans, cert-bundle, kernel audit,
                     external checker, Truth Gate runners and classifier, final 4-sort) + fixture tests
formats/             lock schemas (canonical + legacy) and the certificate schema
templates/           Semantics.lean, AxiomAudit.lean, lakefile snippet, observation pass, NOTICE,
                     header policy example, consumer workflow, four-sort claim-map template
skills/              agent-facing skills: lean-truth-gate, lean-semantics-lock, PipelineHalt chat
                     protocol, titan-audit, lean-standard-stack, RecurringAlignment pointer
docs/                architecture, halt semantics, lock formats and migration, certificate contract,
                     failure classes, four-sort contract, provenance, related tools, paper outline
examples/            minimal-consumer
```

## Related tools (composed, not forked)

* [PipelineHalt](https://github.com/BenFrohman/PipelineHalt) does paper-vs-Lean alignment and provides
  the Truth Gate checker. Gates 5 and 6 build it from its public repository at a pinned commit.
* [Titan-Audit paper](https://doi.org/10.5281/zenodo.24293479) describes a related approach to axiom audits and vacuity checks.
* [RecurringAlignment](https://github.com/BenFrohman/RecurringAlignment) detects conversation drift for
  long agent sessions (MIT).

See [docs/RELATED-TOOLS.md](docs/RELATED-TOOLS.md).

## What it does not do

* It doesn't prove anything about mathematics beyond what the kernel checked for the locked statements.
* The four-sort gate checks recorded paper-vs-Lean statement alignment and halts on mismatch; it does not
  recover unwritten intent and does not certify mathematics beyond the kernel check.
* The PipelineHalt alignment is heuristic token matching, not a semantic proof of faithfulness.
* A local run is a development log, never a certificate. The only certificate of record is the CI
  artifact `lean-certificate-<sha>` for the exact commit ([docs/CERTIFICATE.md](docs/CERTIFICATE.md)).
  Certificates are only ever vended by the CI `lake build` run; they are never hand-written.
* It never edits the paper. When the paper lags the kernel-checked Lean, the documented procedure is: fix
  the paper first, rebuild and commit it, then rerun the final check
  ([docs/HALT-SEMANTICS.md](docs/HALT-SEMANTICS.md)).
* There is no author-approval CI job. An author's approval of a locked statement is recorded **in the
  lock file** and checked like any other field.

## Citation

Please cite [CITATION.cff](CITATION.cff) and the published Zenodo record: [10.5281/zenodo.23927311](https://doi.org/10.5281/zenodo.23927311).
