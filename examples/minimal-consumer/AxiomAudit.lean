/-
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman
-/

import MinimalConsumer

/-!
# AxiomAudit

`#print axioms` for every public theorem; run by the certify gate (`lake env lean AxiomAudit.lean`).
Every output line must read "does not depend on any axioms" or list only propext, Classical.choice, Quot.sound.
-/

#print axioms MinimalConsumer.formal_holds
#print axioms MinimalConsumer.intended_correspondence
#print axioms MinimalConsumer.headline
