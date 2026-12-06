# Architecture: the gate order

```
consumer push / PR
  └─ lean-truth-gate.yml (workflow_call, pinned commit SHA)
       1 lean-header ─► 2 no-skip ─► 3 certify ─► 4 kernel-certificate ─► 5 truth-gate ─► 6 pipelinehalt ─► 7 four-sort
```

Each job `needs:` the previous one, so a later gate never runs on a commit that an earlier gate rejected.
Every reusable workflow can also be called on its own.

| Gate | Workflow | Scripts (this repo) | Artifact |
|---|---|---|---|
| 1 | `lean-header.yml` | `scripts/lean_header.py --check --author …` | none |
| 2 | `no-skip.yml` | `scripts/check_no_skips.py` | none |
| 3 | `certify.yml` | `scripts/cert-bundle.sh` → `scripts/check_no_sorry.py`, consumer `AxiomAudit.lean` | `lean-certificate-<sha>` or `lean-attempt-FAILED-NOT-A-CERTIFICATE-<sha>` |
| 4 | `kernel-certificate.yml` | `check_no_skips.py`, `check_lean_coverage.py`, `kernel/sorry_scan.py`, `kernel/gen_audit.py`, `kernel/check_audit.py`, `kernel/leanchecker_exact.sh` | `kernel-certificate-<sha>` |
| 5 | `truth-gate.yml` | `truth_gate_classify.py lint` / `stale-base`, `truth-gate.sh` → `verify-lock.sh` (canonical) or `verify-lock-legacy.sh` + `truth_gate_check.py` (legacy) → `truth_gate_classify.py report` | `truth-gate-report-<sha>` |
| 6 | `pipelinehalt.yml` | PipelineHalt CLI (`check --ci`) from the public repo at a pinned SHA | `pipelinehalt-<sha>` |
| 7 | `four-sort.yml` | last-mile paper-vs-Lean sort; see [FOUR-SORT.md](FOUR-SORT.md) | `scripts/final_4sort.py` |

## Why this order
1. **Headers** are cheap and catch an unattributed file before anything else runs.
2. **No-skip** reads the consumer's own CI first. If a workflow can pass over a failure, every later gate's
   green means nothing.
3. **Certify** is the certificate of record. It builds from the committed manifest and runs the sorry scan
   and `#print axioms`.
4. **Kernel certificate** goes further. Every tracked file must be covered, every theorem the build produces
   is audited (not only the ones listed in `AxiomAudit.lean`), and every module is replayed by an external
   kernel checker.
5. **Truth Gate** asks whether the certified proofs inhabit the **locked, author-approved** paper statement.
6. **PipelineHalt** compares the paper's claims with the Lean statements and halts on SILENT, NARROWER,
   CONDITIONAL or AMBIGUOUS claims.
7. **Four-sort** is the last mile. Once the paper has been updated, every paper claim is sorted against
   the kernel-checked statements, and the PR, merge or publication halts unless every claim is
   "correctly proved".

## How scripts reach the consumer
Every reusable workflow first runs `uses: $/actions/setup`. GitHub resolves `$/` to **this** repository at
the **same commit** as the running workflow, so the scripts are exactly those of the lean-truth-gate commit
the consumer pinned. The action exports `LTG=<that checkout>/scripts` and installs elan with no default
toolchain. The consumer's `lean-toolchain` then selects Lean. `$/` is not available on GitHub Enterprise
Server; that is an open item for GHES users.

## Reproducibility contract
* Toolchain: the consumer's `lean-toolchain`. Dependencies: the consumer's **committed** `lake-manifest.json`.
  `cert-bundle.sh` refuses to build if it differs from `HEAD`.
* Mathlib comes only from `lake exe cache get` (run when the manifest names `mathlib`). Nothing here deletes
  `.lake`, runs `lake clean`, or rebuilds Mathlib from source.
* Versions (elan, lake, lean), the manifest sha256, the Mathlib rev and America/Chicago timestamps are recorded
  in every certificate.

## What is deliberately absent
* **No author-approval job.** Approval of a locked statement is a field in the lock, checked like any
  other (`a.approval` in PipelineHalt). A pending approval is not a reason for a CI job to pass or fail
  on its own.
* **No exclusions.** No gate has a skip list, file exclusion, draft carve-out or `continue-on-error`.
  Gate 2 enforces this on the consumer, and `self-test.yml` enforces it on this repository.
* **No publishing.** Nothing here deposits to Zenodo or any archive, and no workflow needs a secret.
