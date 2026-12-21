import Blank

/-! The single all-blank branch of a feasible policy gives a common
integer walk, even beyond the last physically realizable blank history.
At each prefix, the same remaining policy works for all surviving starts. -/

namespace Rotary

theorem slot_small {n : Nat} {y : Int} (hy : 0 ≤ y) (hyn : y < (n : Int)) :
    slot n y = y.toNat := by
  unfold slot
  rw [Int.emod_eq_of_lt hy hyn]

theorem slot_lt {n : Nat} (hn : 0 < n) (y : Int) : slot n y < n := by
  unfold slot
  have := Int.emod_lt_of_pos y (show 0 < (n : Int) by omega)
  omega

def delta : Move → Int
  | .cw => 1
  | .ccw => -1
  | .stay => 0

theorem step_slot {n : Nat} (hn : 0 < n) (x : Int) (d : Move) :
    step n d (slot n x) = slot n (x + delta d) := by
  unfold slot
  rw [← Int.emod_add_emod]
  have lo := Int.emod_nonneg x (show (n : Int) ≠ 0 by omega)
  have hi := Int.emod_lt_of_pos x (show 0 < (n : Int) by omega)
  cases d with
  | cw =>
    simp only [delta, step]
    split
    · have e : x % (n : Int) + 1 = n := by omega
      rw [e, Int.emod_self]
      rfl
    · rw [Int.emod_eq_of_lt (a := x % (n : Int) + 1) (b := n) (by omega) (by omega)]
      omega
  | ccw =>
    simp only [delta, step]
    split
    · have e : x % (n : Int) + -1 = (n : Int) - 1 - n := by omega
      rw [e, Int.sub_emod_right, Int.emod_eq_of_lt (by omega) (by omega)]
      omega
    · rw [Int.emod_eq_of_lt (a := x % (n : Int) + -1) (b := n) (by omega) (by omega)]
      omega
  | stay =>
    simp only [delta, step, Int.add_zero, Int.emod_eq_of_lt lo hi]

/-- Lifted displacement after i blank commands, held fixed beyond the horizon. -/
def blankDisp : {m : Nat} → Policy m → Nat → Int
  | 0, _, _ => 0
  | _ + 1, _, 0 => 0
  | _ + 1, p, i + 1 => delta (p false).1 + blankDisp (p false).2 i

theorem blankDisp_zero {m : Nat} (p : Policy m) : blankDisp p 0 = 0 := by
  cases m <;> rfl

theorem blankDisp_step {m : Nat} (p : Policy m) (i : Nat) :
    blankDisp p i - 1 ≤ blankDisp p (i+1) ∧ blankDisp p (i+1) ≤ blankDisp p i + 1 := by
  induction i generalizing m with
  | zero =>
    cases m with
    | zero => simp [blankDisp]
    | succ m =>
      rw [blankDisp_zero, blankDisp, blankDisp_zero]
      cases (p false).1 <;> simp [delta]
  | succ i ih =>
    cases m with
    | zero => simp [blankDisp]
    | succ m =>
      have := ih (p false).2
      simp only [blankDisp]
      omega

theorem blankDisp_lip {m : Nat} (p : Policy m) (i j : Nat) (ij : i ≤ j) :
    blankDisp p i - ((j : Int) - i) ≤ blankDisp p j ∧
    blankDisp p j ≤ blankDisp p i + ((j : Int) - i) := by
  induction j with
  | zero =>
    have : i = 0 := by omega
    subst i
    omega
  | succ j ih =>
    by_cases same : i = j + 1
    · subst i
      omega
    have := ih (by omega)
    have := blankDisp_step p j
    omega

/-- One suffix for all starts consistent with the first k blank readings. -/
theorem blank_run {n m k : Nat} (hn : 0 < n) (M : List Nat) (p : Policy m) (hk : k ≤ m) :
    ∃ q : Policy (m-k), ∀ y : Int, (∀ i : Nat, i < k → ¬ Lit n M (y + blankDisp p i)) →
      run n M.contains m p (slot n y) =
      run n M.contains (m-k) q (slot n (y + blankDisp p k)) := by
  induction k generalizing m with
  | zero =>
    refine ⟨p, fun y _ => ?_⟩
    rw [blankDisp_zero, Int.add_zero]
    rfl
  | succ k ih =>
    cases m with
    | zero => omega
    | succ m =>
      obtain ⟨q, hq⟩ := ih (p false).2 (by omega)
      rw [Nat.succ_sub_succ_eq_sub]
      refine ⟨q, ?_⟩
      intro y hy
      have first : M.contains (slot n y) = false := by
        simpa [Lit, blankDisp_zero] using hy 0 (by omega)
      simp only [run, first, step_slot hn, blankDisp, ← Int.add_assoc]
      apply hq
      intro i hi
      simpa only [blankDisp, Int.add_assoc] using hy (i+1) (by omega)

theorem blank_path {n m e : Nat} {M : List Nat}
    (hm : 1 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m + 1) (h : feasible n M m) :
    ∃ z, Blank n m e M z := by
  obtain ⟨p, hp⟩ := h
  have pos : 0 < n := by omega
  have suffix : ∀ k : Nat, k ≤ m → ∃ q : Policy (m-k), ∀ y : Int,
      (∀ i : Nat, i < k → ¬ Lit n M (y + blankDisp p i)) →
      run n M.contains (m-k) q (slot n (y + blankDisp p k)) = 0 := by
    intro k hk
    obtain ⟨q, hq⟩ := blank_run pos M p hk
    refine ⟨q, ?_⟩
    intro y hy
    rw [← hq y hy]
    exact hp _ (List.mem_range.mpr (slot_lt pos y))
  refine ⟨blankDisp p, blankDisp_zero p, fun i j hle _ => blankDisp_lip p i j hle, ?_, suffix⟩
  intro t _ ht y lo hi
  obtain ⟨q, hq⟩ := suffix t ht
  apply Classical.byContradiction
  intro none
  have same : ∀ i : Nat, i < t → ¬ Lit n M (y + blankDisp p i) :=
    fun i hlt hit => none ⟨i, hlt, hit⟩
  have close := distance_bound (hq y same)
  rw [slot_small (by omega) (by omega)] at close
  omega

#print axioms Rotary.blank_path

end Rotary
