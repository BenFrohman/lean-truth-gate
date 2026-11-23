# Lock formats: one schema, and a migration note

The author's repositories currently use two generations of Truth Gate lock. lean-truth-gate reads both,
writes and recommends one, and keeps one schema per format in [`formats/`](../formats).

| | Canonical: `truth-gate.lock.json` | Legacy: `TRUTH_GATE.lock` |
|---|---|---|
| Origin | PipelineHalt (`pipelinehalt/truth-gate-lock/v1`), used by p2q-jumps-lean and the PipelineHalt templates | failure-class family of Nov 17, 2026 (torus-fourier-ns-lemmas, eth-conflict-clause-lattice, HODGE, several tether repos, NS) |
| Schema | [`truth-gate.lock.schema.json`](../formats/truth-gate.lock.schema.json) = v1 ([vendored unchanged](../formats/truth-gate.lock.v1.schema.json)) + optional `leanTruthGate` | [`TRUTH_GATE.lock.legacy.schema.json`](../formats/TRUTH_GATE.lock.legacy.schema.json) |
| What is pinned | `paper_claim` source and elaborated hashes, Lean structural hash, `intended_correspondence` hashes, the dependency closure, headlines, auxiliary theorems, commit, toolchain, provenance (`@paper @sha256 @section @quote`) | sha256 of the lock region in `Semantics.lean`, paper path and sha256, main theorems |
| Approval | `approval {approvedBy, approvedAt, digest}`, written by the author with `pipelinehalt truth-gate approve`; any other edit invalidates the digest | none in the lock; the lock region hash is the pin |
| Checker | `scripts/verify-lock.sh` (PipelineHalt): preflight → compile Semantics → **observation pass** → `lake build` with the in-build `#eval` audit → `scripts/SemanticsLock.lean` → `truth-gate check` | `scripts/verify-lock-legacy.sh` → `truth_gate_check.py` + `truth_gate_classify.py lint` + the project's `TruthGateAudit.lean` |
| Verdict | both end in the same classified `TRUTH GATE VERDICT` (`scripts/truth-gate.sh`) | same |

`scripts/truth-gate.sh` picks the format from the file present. If **both** files are present, it fails with
LOCK-FORM: a half-finished migration must never pass on whichever lock happens to be checked.

## Legacy keys that change meaning
* `draft_dirs`: **never honored.** A non-empty list is a LOCK-FORM failure, and a `sorry` in any folder is a
  KERNEL/PROOF failure. This follows the author's rule that a `sorry` line is never skipped or avoided to
  reach "0 sorry". The no-skip guard also flags the key.
* `lean_roots`: **ignored.** Every tracked `.lean` file is scanned and linted. The no-skip guard flags a
  hand-written root list.

## Migrating `TRUTH_GATE.lock` → `truth-gate.lock.json`
There is no automatic converter, on purpose. The canonical lock pins elaborated hashes that only Lean can
compute, and its approval must come from the author. The steps:

1. Keep `TRUTH_GATE.lock` in place until step 6. Run the legacy gate once and record its verdict.
2. In `Semantics.lean`, give `paper_claim` the PipelineHalt provenance doc comment: `@paper` (the legacy
   `paper_path`), `@sha256` (`paper_sha256`), `@section` (the `PAPER_SECTION:` line), and `@quote` (the text
   between `PAPER_QUOTE_BEGIN` and `PAPER_QUOTE_END`). **Do not change the statement.** If the statement
   would have to change, halt and ask the author.
3. `pipelinehalt truth-gate lock --project . --root <semantics_module> --prefix <Pkg> --semantics <semantics_file>
   --headline <each of main_theorems> --paper <paper_path> --claim <label> --out truth-gate.lock.json`
4. Move lint settings: `paper_vocabulary`, `paper_forbidden_names` and `claims` go under `leanTruthGate` in the
   new lock (or stay in `TRUTH_GATE.vocabulary.json`, which is still read). Each `additional_locks` entry
   becomes its own `truth-gate.lock.json`, listed in `leanTruthGate.additionalLocks`.
5. `pipelinehalt truth-gate emit-lean --lock truth-gate.lock.json --out scripts/SemanticsLock.lean` and add the
   `SemanticsLock` default target ([templates/lakefile-snippet.lean](../templates/lakefile-snippet.lean)).
6. **The author** reviews the new lock and runs `pipelinehalt truth-gate approve`. Then, in the same commit,
   delete `TRUTH_GATE.lock` and the project's `TruthGateAudit.lean`, `truth_gate_check.py`, `truth_gate_classify.py`
   and `verify-lock.sh` copies, and switch the workflow to the lean-truth-gate `truth-gate` gate.
7. Compare verdicts. A gate that was green on the legacy lock and is red on the canonical one is a finding to
   report, not something to work around.

## Never
* edit a lock by hand to match a changed statement;
* write an `approval` on the author's behalf;
* keep `draft_dirs` or add any exemption to get a green run.
