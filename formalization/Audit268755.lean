import RecurrenceProof

open OMA.S_oeis_a268755 (a)
open OMA.R_oeis_a268755_R1

theorem every_row_has_unbounded_followers (x K : ℕ) :
    ∃ i : ℕ, 1 ≤ i ∧ a i = x ∧ K < a (i + 1) :=
  highFollowers OMA.solution x K

theorem pair_conjecture_from_descent :
    H2 → type_of% @OMA.S_oeis_a268755.main :=
  OMA.R_oeis_a268755_R1.main OMA.solution

#print axioms every_row_has_unbounded_followers
#print axioms pair_conjecture_from_descent
