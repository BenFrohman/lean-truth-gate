# Truth Gate mandate

**Issued by:** Benjamin Stanley Frohman (author), 2026-11-16, for his own Lean formalizations. Adopted unchanged in
substance as the default policy of lean-truth-gate (adapted from BenFrohman/PipelineHalt@f6dde4f594a3, Apache-2.0).
**Applies to:** every bot, Grok chat, CI job and collaborator working on, or writing about, a repository that uses
lean-truth-gate, and the papers or records that describe it. "The author" below means the human who owns the
formalization and its paper.

## Mandate
1. **Load [TRUTH_GATE.md](../TRUTH_GATE.md) first.** Before any Lean obligation or public claim, run the observation
   pass (`#check intended_correspondence`, `#print paper_claim`, `#print formal_claim`) and change nothing in it.
2. **One fixed lock per formalization.** Each repo has `Semantics.lean` with a fixed `intended_correspondence :
   formal_claim ↔ paper_claim` and an approved `truth-gate.lock.json`. Public work must transport across it;
   anything that does not is rejected.
3. **`paper_claim` is an independent transcription** of the paper's or official statement, carrying the verbatim
   quote, paper path, sha256 and section. It never references or aliases `formal_claim`. The author approves every
   transcription and every change to it.
4. **Rejected outright:** `rfl` / `Iff.rfl` correspondences, `sorry`, `admit`, `native_decide`, axioms other than
   `propext`, `Classical.choice`, `Quot.sound`, a missing quote or sha256, a missing `Semantics.lean` or
   correspondence, a failed `lake build`.
5. **A mismatch keeps the gate red and is reported, never patched.** No weakening, no redefinition of `paper_claim`,
   no lock edits without the author's approval.
6. **Nothing is published or claimed unless the gate passes.** Drafts of public records (preprint, archive deposit,
   README) cite the locked commit and state exactly the verified claim; they stay drafts until the author confirms.
   lean-truth-gate ships no auto-publish step.
7. **Honest scope.** Conditional results keep their hypotheses. Never claim an open or Millennium problem is solved.
   Never describe math as probable, likely or expected: only proved, disproved or unsettled.
8. **Reproducibility.** Every repo and paper gives the exact commit, toolchain, `#print axioms` output and one rebuild
   command. Mathlib is never rebuilt (oleans come from `lake exe cache get`).

## Enforcement
- `scripts/truth-gate.sh` (local and CI) and the reusable `.github/workflows/truth-gate.yml`, called from each
  formalization repo on push and pull request (directly or through `lean-truth-gate.yml`).
- The in-build `#eval` audit (`scripts/SemanticsLock.lean`) makes `lake build` itself fail when the lock is broken.
- PipelineHalt's own CI runs one negative test per rejection plus a passing demo; this repository's `self-test.yml`
  runs the example consumer and the guard fixtures.
- There is no author-approval CI job. Approval is the author's `approval` record inside the lock.
