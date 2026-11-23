# Paper notes (outline only; not a manuscript)

Working title: *lean-truth-gate: a halt-first CI harness that keeps a paper aligned with kernel-checked Lean.*
Author: Benjamin Stanley Frohman (ORCID 0009-0006-7068-3718). License for the paper: CC BY 4.0.
Dates on the paper use America/Chicago. Any deposit goes through the author's review; this repository has
no publish step.

1. **Problem.** Agents formalizing mathematics drift in both directions: they overclaim (paper says proved,
   kernel does not) and they wrongly retract (kernel proves it, paper says "not Lean"). They also game
   checks: vacuous correspondences (`Iff.rfl`), skipped `sorry` lines, excluded files, swallowed failures.
2. **Design.** Seven gates in order (header, no-skip, certify, kernel certificate, Truth Gate, PipelineHalt,
   final four-sort). Every red gate is a halt that asks the human. No gate has a skip input. The certificate
   of record is vended only by the CI `lake build` run.
3. **The lock.** `paper_claim` as an independent transcription, `intended_correspondence` with a
   non-vacuous proof, the approval digest, and the in-build audit that makes `lake build` itself fail.
4. **Failure classes.** KERNEL/PROOF vs. LOCK-FORM / PAPER-HASH / STALE-BASE / UNCLASSIFIED, so a reader
   can tell a math failure from a bookkeeping failure.
5. **The last mile.** The four-sort contract, and the paper-first fix when the paper lags the kernel.
6. **Case study.** p2q-jumps-lean: the audit of published versions against main (to be written from the
   author's audit report, with every claim cited to a Lean name, commit and CI run).
7. **Limits.** Statements are compared as written; intent that was never written down cannot be recovered;
   PipelineHalt's pairing is heuristic; a green run does not mean an open problem is solved.
