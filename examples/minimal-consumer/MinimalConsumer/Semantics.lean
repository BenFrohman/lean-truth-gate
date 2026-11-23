/-
Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Benjamin Stanley Frohman
-/

/-!
# MinimalConsumer.Semantics

Truth Gate lock for the toy example: `paper_claim` transcribes the example paper's Theorem 1 literally,
independently of `formal_claim`.
-/

namespace MinimalConsumer

/-- The example paper's Theorem 1, transcribed literally and independently of `formal_claim`.
@paper: paper/paper.tex
@sha256: 37cd3371208b706431bd9f9663252bcd1d20a46cd99fffcbd5c1112705d761b6
@section: Theorem 1 (thm:main)
@quote: "For all natural numbers $a$ and $b$, $a + b = b + a$"
-/
def paper_claim : Prop := ∀ a b : Nat, a + b = b + a

/-- What the development proves, in its own form. -/
def formal_claim : Prop := ∀ m n : Nat, n + m = m + n

theorem formal_holds : formal_claim := fun m n => Nat.add_comm n m

/-- Fixed once: the two statements are equivalent (binder order and sides swapped). -/
theorem intended_correspondence : formal_claim ↔ paper_claim :=
  ⟨fun h a b => h b a, fun h m n => h n m⟩

/-- Public headline, obtained by transport across the lock. -/
theorem headline : paper_claim := intended_correspondence.mp formal_holds

end MinimalConsumer
