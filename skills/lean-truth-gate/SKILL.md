---
name: lean-truth-gate
description: >-
  Use when a Lean 4 repository runs, or should run, the lean-truth-gate CI gates (header, no-skip, certify,
  kernel-certificate, truth-gate, pipelinehalt, final four-sort), when a gate is red, or before writing any
  paper, abstract, README or archive text about a Lean result. Covers how to plug the gates in, what each
  failure class means, and the halt rule: stop and ask the human on any mismatch.
---
<!--
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman
-->
# lean-truth-gate

## 1. Plug it in
1. Check that the repository is a working Lake project with `lean-toolchain`, a committed
   `lake-manifest.json` and a lakefile.
2. Copy `templates/consumer-workflows/lean-truth-gate.yml` to `.github/workflows/` and pin a lean-truth-gate
   commit SHA. Set `author`.
3. Add `AxiomAudit.lean` (`templates/AxiomAudit.lean`) with one `#print axioms` line per public theorem.
4. Add the Truth Gate lock: `Semantics.lean` (`templates/Semantics.lean`), then
   `pipelinehalt truth-gate lock ...` and `pipelinehalt truth-gate emit-lean ...`. **The author** runs
   `pipelinehalt truth-gate approve`. An agent never approves a lock and never writes an approval into one.
5. Add `.pipelinehalt/anchor.json` (`pipelinehalt extract --from paper.tex`) for gate 6.
6. Push once, and push sparingly: the kernel gates are long. The certificate is the CI artifact for that
   commit.

## 2. The observation pass (always first)
`#check intended_correspondence`, `#print paper_claim`, `#print formal_claim`. Confirm that `paper_claim`
matches the quoted English claim and is not an alias of `formal_claim`, and that the goal you are about to
work on is the paper side. Change nothing during this step.

## 3. Reading a red gate
| Gate | Message | What it means | What you do |
|---|---|---|---|
| lean-header | `header drift: F.lean` | header block missing or misplaced | fix the header (it never changes declarations) |
| no-skip | `file:line: <kind>` | a construct lets a check pass over something | remove the construct; never add an allow-list |
| certify | `STATUS FAILED: <reason>` | build, scan or `#print axioms` failed | fix the proof or the build; the failed record is NOT a certificate |
| kernel-certificate | `COVERAGE FAIL`, `AUDIT FAIL`, `<module>: FAILED` | uncovered file, nonstandard axiom, replay failure | prove it or report it; never exclude the file |
| truth-gate | `KERNEL/PROOF` | a proof does not check | proof work, or halt and report |
| truth-gate | `LOCK-FORM` | the lock is worded wrongly; **not a math failure** | halt: the author rewrites and re-approves the lock |
| truth-gate | `PAPER-HASH` | paper changed after the lock | halt: the author confirms the paper change and the hash update |
| truth-gate | `STALE-BASE` | judged against an old `main` | update the branch; not a math failure |
| pipelinehalt | exit 2 `HALT` | open questions | relay every question **verbatim with its id**; never answer it yourself |
| pipelinehalt | exit 1 drift | drift above threshold after answers | report; never edit claims or Lean to lower the score |
| four-sort | OVERCLAIM / WRONGLY-RETRACTED / WORDING-DRIFT / UNMAPPED / UNJUDGED / MAP-ORPHAN | last-mile paper-vs-Lean sort | halt; PAPER-FIX means fix the paper first and rerun; HUMAN is for the author; never weaken a claim |

## 4. The halt rule
On any red gate: stop, then report the gate, the class, the exact message, the file and line, and what
would have to be true for it to pass. Ask the human. Do not:
* weaken, narrow, condition or rename a statement so a gate passes;
* redefine `paper_claim`, edit the lock, or change the paper hash without the author;
* add an exclusion, skip list, draft folder, `continue-on-error` or an always-true alternative;
* skip a `sorry` line, or avoid one, to reach "0 sorry";
* call a local log a certificate, or hand-write or edit one (certificates are only vended by the CI
  `lake build` run).

When the paper lags the kernel-checked Lean (sort 2 in the four-sort), fix the paper first: state exactly
the kernel-checked statement with its Lean name, commit and CI run, rebuild and commit the paper, then rerun
the final check. A fix that would weaken or hide a claim, and any overclaim, is a halt instead.

## 5. Honest scope
A green pipeline means the kernel accepted proofs of the locked statements with standard axioms, and
the listed heuristics found no difference between paper and Lean. It does not mean the transcription
is faithful (that needs the author or an independent reviewer). It does not mean any open problem is
solved, and it does not recover intent the paper never wrote down. Public text states exactly the locked
`paper_claim`, plus the commit SHA, toolchain, `#print axioms` output and the CI run that certified it.
