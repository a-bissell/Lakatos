import Blank

/-! Reflect a blank-history witness, swapping clockwise and counterclockwise.
    Fix indices outside the ring so no bound on the list of marks is needed. -/
namespace Rotary

private def reflectPos (n x : Nat) := if x = 0 ∨ n ≤ x then x else n-x

private theorem reflect_twice (n x : Nat) : reflectPos n (reflectPos n x) = x := by
  unfold reflectPos
  split <;> (try split) <;> omega

private theorem reflect_mem (n x : Nat) (M : List Nat) :
    reflectPos n x ∈ M.map (reflectPos n) ↔ x ∈ M := by
  constructor
  · intro hx
    obtain ⟨y, hy, eq⟩ := List.mem_map.mp hx
    have same := congrArg (reflectPos n) eq
    rw [reflect_twice, reflect_twice] at same
    exact same ▸ hy
  · intro hx
    exact List.mem_map.mpr ⟨x, hx, rfl⟩

private theorem reflect_slot {n : Nat} (hn : 0 < n) (y : Int) :
    slot n ((n : Int) - y) = reflectPos n (slot n y) := by
  unfold slot reflectPos
  rw [← Int.neg_emod_eq_sub_emod, Int.neg_emod, Int.natAbs_natCast]
  have lo := Int.emod_nonneg y (show (n : Int) ≠ 0 by omega)
  have hi := Int.emod_lt_of_pos y (show (0 : Int) < n by omega)
  split
  · next hd => rw [Int.emod_eq_zero_of_dvd hd]; simp
  · next hd =>
      have ne : y % (n : Int) ≠ 0 := fun eq => hd (Int.dvd_of_emod_eq_zero eq)
      split <;> omega

private theorem reflect_lit {n : Nat} (hn : 0 < n) (M : List Nat) (y a : Int) :
    Lit n (M.map (reflectPos n)) (y + -a) ↔ Lit n M ((n : Int) - y + a) := by
  unfold Lit
  rw [show y + -a = (n : Int) - (n - y + a) by omega, reflect_slot hn, reflect_mem]

private def reflectMove : Move → Move
  | .cw => .ccw
  | .ccw => .cw
  | .stay => .stay

private theorem reflect_step {n x : Nat} (hx : x < n) (d : Move) :
    step n (reflectMove d) (reflectPos n x) = reflectPos n (step n d x) := by
  by_cases hx0 : x = 0
  · subst x
    cases d <;> simp [step, reflectMove, reflectPos] <;> (repeat' split) <;> omega
  have hflip : reflectPos n x = n-x := by
    exact ite_eq_right (show ¬(x = 0 ∨ n ≤ x) by omega)
  rw [hflip]
  cases d
  case stay => exact hflip.symm
  all_goals simp only [step, reflectMove, reflectPos]
  all_goals repeat' split
  all_goals omega

private def reflectPolicy : (t : Nat) → Policy t → Policy t
  | 0, _ => ()
  | t+1, p => fun b => (reflectMove (p b).1, reflectPolicy t (p b).2)

private theorem reflect_run {n x : Nat} (hx : x < n) (M : List Nat) (t : Nat)
    (p : Policy t) :
    run n (M.map (reflectPos n)).contains t (reflectPolicy t p) (reflectPos n x) =
      reflectPos n (run n M.contains t p x) := by
  induction t generalizing x with
  | zero => rfl
  | succ t ih =>
    have bit : (M.map (reflectPos n)).contains (reflectPos n x) = M.contains x := by
      rw [Bool.eq_iff_iff, List.contains_iff_mem, List.contains_iff_mem, reflect_mem]
    rw [run, run, bit]
    simp only [reflectPolicy, reflect_step hx]
    exact ih (stays_in_ring hx _) _

theorem mirror_blank {n m e : Nat} {M : List Nat} {z : Nat → Int}
    (hn : n + e = 2*m+1) (hn' : 0 < n) (h : Blank n m e M z) :
    ∃ M' : List Nat, M'.length = M.length ∧ Blank n m e M' (fun i => -z i) := by
  refine ⟨M.map (reflectPos n), List.length_map _, ⟨by simp [h.zero], ?_, ?_, ?_⟩⟩
  · intro i j ij jm
    have := h.lip i j ij jm
    constructor <;> omega
  · intro t ht tm y lo hi
    obtain ⟨i, it, lit⟩ := h.cover t ht tm ((n : Int) - y) (by omega) (by omega)
    exact ⟨i, it, (reflect_lit hn' M y (z i)).mpr lit⟩
  · intro k km
    obtain ⟨p, hp⟩ := h.suffix k km
    refine ⟨reflectPolicy (m-k) p, ?_⟩
    intro y blank
    have win := hp ((n : Int) - y)
      (fun i ik lit => blank i ik ((reflect_lit hn' M y (z i)).mpr lit))
    have hx : slot n ((n : Int) - y + z k) < n := by
      unfold slot
      have := Int.emod_lt_of_pos ((n : Int) - y + z k) (show (0 : Int) < n by omega)
      omega
    rw [show y + -z k = (n : Int) - (n - y + z k) by omega,
        reflect_slot hn', reflect_run hx, win]
    simp [reflectPos]

#print axioms Rotary.mirror_blank

end Rotary
