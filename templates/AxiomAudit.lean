/-
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman
-/

-- Template for the certify gate's axiom audit. Copy to your project root as AxiomAudit.lean, replace the
-- copyright block above with your own, import your library, and list EVERY public theorem (and
-- `intended_correspondence`). Do not leave a theorem out to make the audit pass.
import MyPackage

/-!
# AxiomAudit

Run by `scripts/cert-bundle.sh` as `lake env lean AxiomAudit.lean`. The certify gate passes only if every
output line reads "does not depend on any axioms" or lists only `propext`, `Classical.choice`, `Quot.sound`.
`sorryAx`, `Lean.ofReduceBool` / `Lean.trustCompiler` (from `native_decide`) and any other axiom fail it.
-/

#print axioms MyPackage.intended_correspondence
#print axioms MyPackage.main_theorem
