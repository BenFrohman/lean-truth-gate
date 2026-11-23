# The certificate of record

**The only certificate of record is the GitHub Actions artifact `lean-certificate-<commit sha>`, uploaded by
the `certify` gate from a fresh CI run on that exact commit.** A local run of `cert-bundle.sh` writes
`local-dev-logs/<YYYYmmdd-HHMMSS-CT>-<commit>/` with `NOT-THE-OFFICIAL-CERTIFICATE.txt`. That is a
development log, whether it passed or not. A failed CI run uploads `lean-attempt-FAILED-NOT-A-CERTIFICATE-<sha>`.

**Certificates are only ever vended by the CI `lake build` run.** The `lean-certificate-<sha>` artifact is produced by the `certify` gate's own `lake build` on the exact commit and uploaded by that job. Nobody (agent, script or person) writes, edits, assembles or re-signs a certificate by hand, and no local log, screenshot or pasted output is ever presented as one.

## Contents (schema: [formats/certificate.schema.json](../formats/certificate.schema.json))
| File | Content |
|---|---|
| `CERTIFICATE` | present only on a passing CI run: commit, run URL and attempt, the pass statement |
| `FAILED-NOT-A-CERTIFICATE.txt` | present only on a failing CI run |
| `NOT-THE-OFFICIAL-CERTIFICATE.txt` | present only on a local run |
| `STATUS` | `PASS` or `FAILED`, commit, reason |
| `env.txt` | commit, dirty tracked files, lean-toolchain, manifest sha256, Mathlib rev, elan/lake/lean versions, run id, start/finish (America/Chicago), targets, axiom audit file, exit codes |
| `lake-manifest.json`, `lake-manifest.json.sha256`, `lean-toolchain`, `lakefile.*` | the exact inputs |
| `lake-build.log` | full build log |
| `scan-sorry-axiom.log` | full `check_no_sorry.py` output |
| `<AxiomAudit>.lean`, `print-axioms.log` | the audit file and its full `#print axioms` output |
| `cache-get.log` | `lake exe cache get` output (CI) |
| `SHA256SUMS` | sha256 of every other file |

A pass requires `lake build` exit 0, scan exit 0, `#print axioms` exit 0 with non-empty output, and every
output line reading `does not depend on any axioms` or `depends on axioms: [...]` with only `propext`,
`Classical.choice` and `Quot.sound`.

## Checking a downloaded artifact
`python3 scripts/check_certificate.py <dir> --commit <sha>` verifies `SHA256SUMS`, `STATUS PASS`, the
presence of `CERTIFICATE` and the absence of the two "not a certificate" markers, that the commit matches,
and that `print-axioms.log` lists only standard axioms. It does not replace downloading the artifact from
the CI run itself. The run URL inside `CERTIFICATE` must be the run you looked at.

## Kernel certificate artifact
`kernel-certificate-<sha>` holds `environment.txt`, the manifest and its sha256, `build.log`, `coverage.txt`,
`sorry-scan.txt`, `KernelCertificateAudit.lean`, `modules.txt`, `axioms.raw.txt`, `axioms.txt` and
`leanchecker.txt`. It is uploaded whether the run passed or failed; its job status is what counts.
