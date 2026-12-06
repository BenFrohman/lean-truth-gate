# Provenance

All sources are public repositories by Benjamin Stanley Frohman (GitHub `BenFrohman`), read at these commits:

| Short | Repository @ commit | Commit date (America/Chicago) | License |
|---|---|---|---|
| PH | BenFrohman/PipelineHalt @ `f6dde4f594a3b5cbaecdb01952da110901af7347` | 2026-11-17 01:55 CST | Apache-2.0 |
| TA | BenFrohman/titan-audit @ `4b4af1e9e2156cada1bee279b69789cdbc781498` | 2026-11-17 01:32 CST | Apache-2.0 |
| RA | BenFrohman/RecurringAlignment @ `ee5a22ab7763c88362a1b06f306bad139814fca7` | 2026-11-10 18:47 CST | MIT (referenced only, no code vendored) |
| TF | BenFrohman/torus-fourier-ns-lemmas @ `43e250600d88e6047b25cc27d53e8debeac41baf` | 2026-11-17 03:34 CST | Apache-2.0 |
| P2Q | BenFrohman/p2q-jumps-lean @ `1f2b324e8d1e90d829f6e210e4c259faf2dae0c1` (main, after PR #10) | 2026-11-23 13:58 CST | Apache-2.0 |
| P2Q@#32 | same repository @ `b099edaf4bb5ebce423734300c03db8c1bd6be8c` (merge of PR #32; four-sort on main) | 2026-12-01 20:11 CST | Apache-2.0 |
| SK | the author's `lean-semantics-lock` agent skill (author's own text) | 2026-11 | Apache-2.0 here |

"Verbatim" = unchanged except an added copyright/provenance header. "Adapted" = generalized (inputs instead of
project constants, tokens and private-repo assumptions removed). "New" = written for lean-truth-gate.

| File | Source | Kind |
|---|---|---|
| `LICENSE` | P2Q `LICENSE` | verbatim (Apache-2.0 text) |
| `NOTICE`, `CITATION.cff`, `README.md`, `AGENTS.md`, `.gitignore` | — | new |
| `TRUTH_GATE.md` | PH `TRUTH_GATE.md` | adapted (links, harness order, rejections outside PH) |
| `docs/MANDATE.md` | PH `docs/MANDATE.md` | adapted (generic; no Zenodo drift inventory; no auto-publish) |
| `docs/ARCHITECTURE.md`, `HALT-SEMANTICS.md`, `CERTIFICATE.md`, `LOCK-FORMATS.md`, `RELATED-TOOLS.md`, `PAPER-NOTES.md`, `PROVENANCE.md` | — | new |
| `docs/FOUR-SORT.md` | P2Q `FINAL_CHECK.md` at `b099edaf4bb5` | adapted (generic examples; paper-first loop and CI-only certificates) |
| `templates/final-check/claim-map.json` | — | new |
| `docs/FAILURE-CLASSES.md` | TF Truth Gate failure classes (`scripts/truth_gate_classify.py` docstrings, `TRUTH_GATE.md`) | adapted |
| `.github/workflows/lean-header.yml` | P2Q `.github/workflows/lean-header.yml` | adapted (author/license inputs) |
| `.github/workflows/no-skip.yml` | P2Q no-skip guard (`scripts/check_no_skips.py` step in `kernel-certificate.yml`) | adapted (own reusable workflow) |
| `.github/workflows/certify.yml` | P2Q `.github/workflows/certify.yml` | adapted (consumer toolchain/manifest, inputs, no project paths) |
| `.github/workflows/kernel-certificate.yml` | P2Q `.github/workflows/kernel-certificate.yml` (post-PR #10: fails when no checker) | adapted (steps moved to scripts) |
| `.github/workflows/truth-gate.yml` | PH `templates/truth-gate/truth-gate.yml` / `.github/workflows/truth-gate.yml` + TF `.github/workflows/truth-gate.yml` (lock-form-lint job) | adapted (public PH at a pinned SHA, no token) |
| `.github/workflows/pipelinehalt.yml` | P2Q / TF `.github/workflows/pipelinehalt.yml` (the per-repo family; PH CLI) | rewritten generically: no `PIPELINEHALT_TOKEN`, no private checkout |
| `.github/workflows/four-sort.yml` | P2Q `.github/workflows/final-4sort.yml` at `b099edaf4bb5` (PR #32 merge; file identical on later main) | adapted (`project` / `paper` / `claim-map` inputs, `$/actions/setup`, no project-specific paths) |
| `.github/workflows/lean-truth-gate.yml`, `self-test.yml`, `actions/setup/action.yml` | — | new |
| `scripts/lean_header.py` | P2Q `scripts/lean_header.py` (same tool as TA/PH/TF copies) | adapted (`--author`, `--license-line`; project hack removed) |
| `scripts/check_no_skips.py` | P2Q `scripts/check_no_skips.py` | adapted (root argument; scans `actions/`) |
| `scripts/check_lean_coverage.py` | P2Q `scripts/check_lean_coverage.py` | adapted (root argument) |
| `scripts/check_no_sorry.py` | P2Q `scripts/check_no_sorry.py` | verbatim |
| `scripts/cert-bundle.sh` | P2Q `scripts/cert-bundle.sh` | adapted (`PROJECT_DIR`, `AXIOM_AUDIT`; shellcheck fixes) |
| `scripts/kernel/sorry_scan.py`, `gen_audit.py`, `check_audit.py` | P2Q `certificates/tools/` | adapted (`gen_audit` reads `srcDir`) |
| `scripts/kernel/leanchecker_exact.sh` | P2Q `kernel-certificate.yml` step "External kernel re-check" | extracted; adds a vacuous-module failure |
| `scripts/verify-lock.sh` | PH `scripts/verify-lock.sh` | verbatim + shellcheck fixes |
| `scripts/verify-lock-legacy.sh` | TF `scripts/verify-lock.sh` | derived (no draft-folder carve-out, no swallowed failures) |
| `scripts/final_4sort.py` | P2Q `scripts/final_4sort.py` at `b099edaf4bb5` | adapted (`--project`, `--paper`) |
| `scripts/truth-gate.sh`, `lint-workflows.sh`, `check_certificate.py` | — | new |
| `scripts/truth_gate_classify.py` | TF `scripts/truth_gate_classify.py` | adapted (reads both lock formats; PH check-id mapping) |
| `scripts/truth_gate_check.py` | TF `scripts/truth_gate_check.py` | adapted (draft key fails; all tracked `.lean`) |
| `scripts/tests/test_truth_gate_classify.py` | TF `scripts/tests/test_truth_gate_classify.py` | adapted (+6 extension tests) |
| `scripts/tests/test_guards.py` | — | new |
| `formats/truth-gate.lock.v1.schema.json` | PH `templates/truth-gate/truth-gate.lock.schema.json` | verbatim |
| `formats/truth-gate.lock.schema.json`, `TRUTH_GATE.lock.legacy.schema.json`, `certificate.schema.json` | — | new (legacy schema describes TF's `TRUTH_GATE.lock`) |
| `templates/Semantics.lean`, `lakefile-snippet.lean`, `observation-pass.md` | PH `templates/truth-gate/` | verbatim |
| `templates/LEAN_HEADER.frohman-example.md` | P2Q `LEAN_HEADER.md` | verbatim |
| `templates/AxiomAudit.lean`, `NOTICE.template`, `consumer-workflows/lean-truth-gate.yml` | — | new |
| `skills/lean-truth-gate/SKILL.md`, `skills/grok-chat-prompt.md`, `skills/recurring-alignment/SKILL.md` | — | new (the last is a pointer to RA) |
| `skills/titan-audit/SKILL.md` | TA `agent-skills/titan-audit/SKILL.md` | adapted (uses the published action) |
| `skills/lean-standard-stack/SKILL.md`, `StandardStack.lean` | TA `agent-skills/lean-standard-stack/` | verbatim + provenance note |
| `skills/pipelinehalt/chat-protocol.md` | PH `templates/chat-protocol.md` | verbatim |
| `skills/lean-semantics-lock/SKILL.md` | SK | verbatim + header and no-approval-job note |
| `examples/minimal-consumer/**` | — | new (`scripts/SemanticsLock.lean` and `truth-gate.lock.json` generated by PH at the pinned commit) |

## Deliberately not included
* Anything from the author's eight private repositories.
* Secrets and tokens (`PIPELINEHALT_TOKEN` checkouts), `*.pem` signing keys, committed `__pycache__`.
* The Zenodo auto-publish scaffold. lean-truth-gate never publishes anything.
* Any author-approval CI job. It was removed from the author's practice permanently.
* Project-specific certificate logs, lock generators (`make-lock*.py`, `verify-lock-L2.py`) and math search scripts.
* titan-audit's engine, signing and `lean-kernel-gate` (used as a separate action, see RELATED-TOOLS.md),
  and the project-specific `frohmanian-lean-encoding` skill.
* RecurringAlignment code (MIT; referenced, not vendored).
