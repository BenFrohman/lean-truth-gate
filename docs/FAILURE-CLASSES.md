# Truth Gate failure classes

`scripts/truth_gate_classify.py report` sorts every Truth Gate failure into exactly one class and prints a
`TRUTH GATE VERDICT` block. It is vendored from torus-fourier-ns-lemmas@43e250600d88 and extended to read
the canonical lock and PipelineHalt's report.

| Class | Meaning | Is it a math failure? |
|---|---|---|
| `KERNEL/PROOF` | `lake build` fails; `sorry`/`admit`/`native_decide`/`axiom` anywhere; nonstandard axioms; a missing or ill-typed locked declaration; `intended_correspondence` does not check; no headline has type `paper_claim`; a headline does not transport | **Yes**. This is the only class ever described as a proof failure |
| `LOCK-FORM` | the lock is worded wrongly: repository Props or definitions inside `paper_claim` instead of an independent transcription, a vacuous alias, an `rfl` correspondence, a partial lock, an edited locked statement, missing quote/section, a legacy draft-folder list | No: "lock wording/form problem, not a math failure" |
| `PAPER-HASH` | the paper file changed after the lock; prints the line diff and the exact hash update required | No |
| `STALE-BASE` | a PR was judged against an older `main` that has since changed a lock, Semantics file, paper or gate script; the gate re-merges onto the current base | No |
| `UNCLASSIFIED` | anything not recognized, including PipelineHalt `d.*` paper-vs-lock alignment halts | Not presumed; read the message |

Every class is a failure and a halt. Only the explanation differs.

## Canonical-lock mapping (PipelineHalt check ids)
`a.paper-sha256` → PAPER-HASH · `a.semantics-clean`, `a.lean-run`, `b.kind`, `b.axioms`, `b.native`,
`b.formal`, `c.transport`, `c.certificate`, `o.observed` → KERNEL/PROOF · `b.nontrivial`, `c.aux-headline`,
other `a.*` → LOCK-FORM · `d.*` → UNCLASSIFIED.
`verify-lock.sh` REJECT reasons: `missing-*`, `lock-script` → LOCK-FORM · `lake-build-failed`,
`observation` → KERNEL/PROOF.

Fixtures for every class are in `scripts/tests/test_truth_gate_classify.py`.
