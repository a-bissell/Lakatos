import Spacing

/-!
Finite witnesses for the constructive bound. Direct policy checks cover the
35 admissible sizes below diameter 21. For diameters 21 through 63, the 86
lists of gaps are checked against the hypotheses of the spacing lemma.
Every finite check is reduced in the kernel.
-/

namespace Rotary

private def restAtHome : (t : Nat) → Policy t
  | 0 => ()
  | t+1 => fun _ => (.stay, restAtHome t)

private theorem rest_ok (n : Nat) (mark : Nat → Bool) (t : Nat) :
    run n mark t (restAtHome t) 0 = 0 := by
  induction t with
  | zero => rfl
  | succ t ih => exact ih

/- A one-sided check needs no search below a branch already at home.
   Elsewhere it only tries the two directions. Its success suffices. -/
private def quick (n : Nat) (mark : Nat → Bool) : Nat → List Nat → Bool
  | 0, S => S.all (· == 0)
  | t+1, S =>
    (S.all fun x => decide (x ≤ t+1 ∨ n ≤ x + (t+1))) &&
    [false, true].all fun b =>
      let G := S.filter fun x => mark x == b
      G.all (· == 0) ||
        [Move.ccw, Move.cw].any fun d => quick n mark t (G.map (step n d))

private theorem quick_sound (n : Nat) (mark : Nat → Bool) (t : Nat) (S : List Nat)
    (h : quick n mark t S = true) : win n mark t S = true := by
  induction t generalizing S with
  | zero => exact h
  | succ t ih =>
    rw [quick, Bool.and_eq_true, List.all_eq_true, List.all_eq_true] at h
    rw [win, Bool.and_eq_true, List.all_eq_true, List.all_eq_true]
    refine ⟨h.1, ?_⟩
    intro b hb
    have split := h.2 b hb
    simp only [Bool.or_eq_true] at split
    rcases split with home | moves_ok
    · refine List.any_eq_true.mpr ⟨.stay, by simp [moves], ?_⟩
      refine (win_iff _ _ _ _).mpr ⟨restAtHome t, ?_⟩
      intro x hx
      obtain ⟨y, hy, rfl⟩ := List.mem_map.mp hx
      rw [beq_iff_eq.mp (List.all_eq_true.mp home y hy)]
      exact rest_ok _ _ _
    · obtain ⟨d, hd, ok⟩ := List.any_eq_true.mp moves_ok
      refine List.any_eq_true.mpr ⟨d, ?_, ih _ ok⟩
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
      rcases hd with rfl | rfl <;> simp [moves]

private def smallMarks (n : Nat) : List Nat :=
  let rows : List (List Nat) := [
    [0,1], [0,1,2], [1,3,4], [0,1,2,4], [0,1,3,5], [0,3,4,6],
    [0,3,5,7], [0,1,3,6,8], [0,1,4,7,9], [0,1,4,8,10],
    [0,1,5,9,11], [0,1,6,10,12], [0,2,7,11,13], [0,3,8,12,14],
    [0,5,9,13,15], [0,5,11,14,16], [0,5,11,15,17], [0,1,6,12,16,18],
    [0,6,13,17,19]]
  rows[n/2-2]?.getD [] ++ (if n % 2 = 1 then [n/2] else [])

private def validSmall (n : Nat) : Bool :=
  let M := smallMarks n
  decide M.Nodup && M.all (· < n) &&
    decide (M.length ≤ Nat.log2 (n/2) + 2 + n%2) &&
    quick n M.contains (n/2) (List.range n)

set_option maxHeartbeats 12000000 in
set_option maxRecDepth 8000 in
private theorem smallChecked :
    (List.range 42).all (fun n =>
      if 3 ≤ n ∧ n ∉ [3,5,7,9] then validSmall n else true) = true := by
  decide +kernel

theorem small_layout {n : Nat} (hn : 3 ≤ n) (h : n/2 < 21)
    (ok : n ∉ [3,5,7,9]) :
    ∃ M : List Nat, M.Nodup ∧ (∀ x ∈ M, x < n) ∧
      M.length ≤ Nat.log2 (n/2) + 2 + n%2 ∧ feasible n M (n/2) := by
  have yes := List.all_eq_true.mp smallChecked n (List.mem_range.mpr (by omega))
  rw [ite_eq_left ⟨hn,ok⟩] at yes
  simp only [validSmall, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at yes
  exact ⟨smallMarks n, yes.1.1.1, yes.1.1.2, yes.1.2,
    (win_iff _ _ _ _).mp (quick_sound _ _ _ _ yes.2)⟩

/- Three final gaps, one row per diameter beginning at m = 21. -/
private def mediumList (m e : Nat) : List Nat :=
  let odd : List (List Nat) := [
    [3,5,6], [3,5,7], [3,5,8], [3,6,8], [3,7,8],
    [3,7,9], [3,8,9], [5,7,9], [3,9,10], [5,8,10], [5,9,10],
    [3,5,9], [3,5,10], [3,5,11], [3,5,12], [3,6,12], [3,7,12], [3,7,13], [3,9,12],
    [3,9,13], [3,9,14], [3,10,14], [3,11,14], [3,11,15], [3,12,15], [3,13,15], [3,13,16],
    [3,14,16], [3,15,16], [3,15,17], [3,16,17], [5,15,17], [3,17,18], [5,16,18], [5,17,18],
    [5,17,19], [5,18,19], [6,18,19], [5,19,20], [6,19,20], [7,19,20], [6,20,21], [7,20,21]]
  let even : List (List Nat) := [
    [1,6,7], [3,5,7], [1,7,8], [3,6,8], [3,7,8],
    [3,7,9], [3,8,9], [5,7,9], [3,9,10], [5,8,10], [5,9,10],
    [1,5,11], [1,6,11], [1,7,11], [1,7,12], [1,9,11], [1,9,12], [1,9,13], [1,10,13],
    [1,11,13], [1,11,14], [1,12,14], [1,13,14], [1,13,15], [1,14,15], [3,13,15], [1,15,16],
    [3,14,16], [3,15,16], [3,15,17], [3,16,17], [5,15,17], [3,17,18], [5,16,18], [5,17,18],
    [5,17,19], [5,18,19], [6,18,19], [5,19,20], [6,19,20], [7,19,20], [6,20,21], [7,20,21]]
  let powers := if m < 32 then [1,2,4] else [1,2,4,8]
  let rows := if e = 0 then odd else even
  powers.drop e ++ rows[m-21]?.getD []

private def legalCheck (m : Nat) : Nat → List Nat → Bool
  | r, [] => r == m
  | r, p :: ps => decide (0 < p ∧ p ≤ r+1 ∧ 3*p ≤ m+1) && legalCheck m (r+p) ps

private theorem legal_iff (m r : Nat) (ps : List Nat) :
    legalCheck m r ps = true ↔ Legal m r ps := by
  induction ps generalizing r with
  | nil => simp [legalCheck, Legal]
  | cons p ps ih => simp [legalCheck, Legal, ih, and_assoc]

private def validMedium (m e : Nat) : Bool :=
  let ps := mediumList m e
  decide ps.Nodup && legalCheck m e ps && decide (ps.length + e ≤ m.log2 + 2)

set_option maxHeartbeats 5000000 in
private theorem mediumChecked :
    (List.range 43).all (fun i => (List.range 2).all (validMedium (i+21))) = true := by
  decide +kernel

theorem medium_gaps {m e d : Nat} (hm : 21 ≤ m) (hm' : m < 64) (he : e ≤ 1)
    (lo : 2^d ≤ m) (hi : m < 2^(d+1)) :
    ∃ ps, Spaced m e ps ∧ ps.length + e ≤ d + 2 := by
  have yes := List.all_eq_true.mp mediumChecked (m-21) (List.mem_range.mpr (by omega))
  rw [Nat.sub_add_cancel hm] at yes
  have v := List.all_eq_true.mp yes e (List.mem_range.mpr (by omega))
  have ld : Nat.log2 m = d := (Nat.log2_eq_iff (by omega)).mpr ⟨lo,hi⟩
  simp only [validMedium, Bool.and_eq_true, decide_eq_true_eq, legal_iff, ld] at v
  exact ⟨mediumList m e, v⟩

#print axioms Rotary.small_layout
#print axioms Rotary.medium_gaps

end Rotary
