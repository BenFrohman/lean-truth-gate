# Halt semantics

A **halt** means the pipeline stops, and the agent or person running it reports the exact issue to the
human who owns the claims and waits. A halt is not a retry signal and it is not a puzzle to route around.

## When to halt
* Any gate is red.
* PipelineHalt exits 2: there are open questions. Relay them **verbatim with their ids**; never answer them.
* The observation pass shows that the goal you are about to prove is not the paper side.
* A fix would require weakening, narrowing, conditioning or rewording a statement, editing the lock,
  changing the paper hash, or removing a theorem.
* The final four-sort finds any claim outside "correctly proved".

## The one non-halt fix: paper behind the kernel
**When the paper lags the kernel-checked Lean, fix the paper first.** If a gate (most often the final four-sort) shows the paper understating what is kernel-checked on the exact commit (a result proved in Lean but described as unproved, "not Lean", retracted or weaker), the procedure is: (1) fix the paper so it states exactly the kernel-checked Lean statement, citing its Lean name, commit and CI run; (2) rebuild the paper (PDF) and commit the source and the rebuilt file; (3) rerun the final check on the new commit, so it passes and the same drift cannot return. Exceptions, which are a HALT for the author: any change that would weaken, narrow, condition or hide a claim, and every overclaim (the paper says proved, the kernel does not).

## Certificates
**Certificates are only ever vended by the CI `lake build` run.** The `lean-certificate-<sha>` artifact is produced by the `certify` gate's own `lake build` on the exact commit and uploaded by that job. Nobody (agent, script or person) writes, edits, assembles or re-signs a certificate by hand, and no local log, screenshot or pasted output is ever presented as one.

## What to report
1. Gate and failure class (for example `truth-gate / LOCK-FORM`).
2. The exact message, file and line.
3. Whether it is a math failure. Only `KERNEL/PROOF` is; the classifier says so explicitly.
4. What would have to be true for the gate to pass, without proposing a weakened statement as the fix.

## Never, to turn a gate green
* weaken or cloak a statement (drop a hypothesis's visibility, rename a conditional result as unconditional,
  narrow a domain, change a norm, function space or quantifier);
* redefine `paper_claim`, alias it to `formal_claim`, or prove the correspondence by `rfl`;
* skip a `sorry` line, or avoid one, to obtain "0 sorry" (moving it to a draft folder, excluding the file,
  deleting the declaration);
* add `continue-on-error`, an always-true alternative, an exclusion or a skip list, or disable a step;
* call a local development log a certificate, or write or edit a certificate by hand;
* rebuild Mathlib or clear caches to "fix" a build.

## Honest scope
These gates compare statements **as written**. They cannot recover intent the paper never wrote down. The
kernel certifies only that a proof inhabits the locked proposition. Whether the Lean transcription is faithful
to the English sentence needs the author or an independent reviewer. PipelineHalt's pairing is heuristic.
A green run does not mean an open problem is solved.
