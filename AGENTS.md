# AGENTS.md: lean-truth-gate for CLI agents and chat agents

This file is for any agent (Grok chat, Grok Bot, Cursor, Claude Code, Codex, a CI bot) working in a Lean 4
repository that uses lean-truth-gate, or adding lean-truth-gate to one. Load
[TRUTH_GATE.md](TRUTH_GATE.md) and [skills/lean-truth-gate/SKILL.md](skills/lean-truth-gate/SKILL.md) next.

## Non-negotiable

1. **Observe first, change nothing.** Before any tactic, rewrite or text edit on an obligation, run
   `#check intended_correspondence`, `#print paper_claim`, `#print formal_claim` (or
   `pipelinehalt truth-gate observe --project . --goal-decl <theorem>`). If the goal is not the paper side,
   stop.
2. **A red gate is a HALT.** Report the gate, the failure class and the exact message to the human, then
   wait. Do not retry with a weaker statement, an extra hypothesis, a narrower domain, a redefined
   `paper_claim`, an edited lock, an exclusion, or a disabled step.
3. **Never weaken or cloak a statement.** Do not rename a conditional result so that it reads as
   unconditional, or describe an unproved claim as "data" or "evidence" in a way that implies a proof.
4. **Never skip a `sorry` line, or avoid one, to reach "0 sorry".** A `sorry` is fixed by proving it, or it
   stays and the gate stays red. Moving it to a draft folder, excluding a file, or deleting the theorem
   to make the count zero is forbidden.
5. **Standard axioms only:** `propext`, `Classical.choice`, `Quot.sound`. No `sorry`, `admit`,
   `native_decide` (it adds `Lean.ofReduceBool`) or new `axiom`.
6. **Never rebuild Mathlib or clear caches.** Use the repository's `lean-toolchain`, `lake-manifest.json`
   and `lake exe cache get`.
7. **A local log is not a certificate.** Only the CI artifact `lean-certificate-<sha>` for the exact commit
   is the certificate of record.
8. **Honest scope.** These gates cannot recover intent the paper never wrote down. PipelineHalt's matching
   is heuristic. Never claim an open problem is solved. Report mathematics only as proved, disproved or
   unsettled.

## When the paper is behind the kernel

If a check shows that the paper understates what is kernel-checked (a result proved in Lean but described
as unproved or "not Lean"), the author's standing rule for his own repositories is to fix the paper first,
rebuild and commit it, then rerun the check. The exception is a fix that would weaken or hide a claim, or
any overclaim (paper says proved, kernel does not). Those are a HALT for the author. Other projects should
decide their own rule; the gates only report.

## Running the gates locally (development logs only)

```bash
LTG=/path/to/lean-truth-gate/scripts
python3 $LTG/lean_header.py --check --author "Your Name" .
python3 $LTG/check_no_skips.py .
bash    $LTG/cert-bundle.sh                 # writes local-dev-logs/...: NOT a certificate
lake build && python3 $LTG/check_lean_coverage.py . && python3 $LTG/kernel/sorry_scan.py
PIPELINEHALT="node /path/to/PipelineHalt/dist/src/bin.js" bash $LTG/truth-gate.sh .
```

## Git hygiene used by the author's repositories

Commits are signed, the author and committer are the human author, and there is no `Co-authored-by`
trailer for an AI. Nothing is force-pushed and no history is rewritten without the author's confirmation.
These are the author's policies, shown as an example in
[templates/LEAN_HEADER.frohman-example.md](templates/LEAN_HEADER.frohman-example.md); adopt your own.
