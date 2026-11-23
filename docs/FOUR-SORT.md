# Gate 7: final four-way sort (contract; implementation to be imported)

> **Status: placeholder.** The implementation is being built on branch `feat/final-4sort-gate` of
> BenFrohman/p2q-jumps-lean and will be imported into `.github/workflows/four-sort.yml` (and any scripts it
> needs) **after that pull request passes its own review**. This page records the intended contract, as
> the author stated it on November 23, 2026. It does not specify an implementation, and none is guessed
> here.

## Intended behavior (from the author's request)
* The last-mile check at the very end of every build, after the kernel certify step: the final results
  check between the paper and the formalized, kernel-checked, passing Lean code.
* The paper is already updated (or must be updated) before this gate runs.
* Every paper claim is sorted into exactly one of:
  1. **correctly proved**: the paper says proved and a kernel-checked Lean statement matches it;
  2. **proved in Lean but wrongly retracted or downgraded**: Lean proves it, the paper says unproved,
     "not Lean", or weaker;
  3. **claimed proved with no kernel proof behind it**: an overclaim;
  4. **worded differently from the Lean statement**.
* If every claim is in (1), the push / PR / merge may proceed. Otherwise the gate **halts and states the
  exact issue**. It never edits the paper or the Lean code to make itself pass.
* Honest scope: it compares statements as written and cannot recover intent the paper never wrote down.

## Procedure after a sort-2 halt (paper behind the kernel)
Fix the paper first (state exactly the kernel-checked Lean statement with its name, commit and CI run),
rebuild and commit it, then rerun the final check so the same drift cannot return. The gate never edits
anything itself. A fix that would weaken or hide a claim, and every overclaim (sort 3), is a halt for the
author. The four-sort reads only certificates vended by the CI `lake build` run, never hand-written ones.

## Until the import
`four-sort.yml` fails with `four-sort not imported`. A gate that did not run never passes, so the full
pipeline halts at the last mile. Projects that call gates 1–6 individually are unaffected.

## Import checklist
- [ ] `feat/final-4sort-gate` merged in p2q-jumps-lean after review, with its CI green.
- [ ] Generalize project constants into workflow inputs (paper path, lock/claims source, Lean package).
- [ ] Copy with provenance (repo@commit) into docs/PROVENANCE.md, keeping the Apache-2.0 header.
- [ ] Add fixtures: one per sort class plus an all-proved pass.
- [ ] The no-skip guard passes on the imported files.
