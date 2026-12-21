import Rotary

namespace Rotary

/- A start at t+1, with t+1 ticks and strictly more than twice as many
   detents, has only one possible first command on a successful run. -/
private theorem forced_ccw {n t : Nat} {d : Move} (hn : 2 * (t+1) < n)
    (h : step n d (t+1) ≤ t ∨ n ≤ step n d (t+1) + t) : d = .ccw := by
  cases d <;> simp only [step] at h <;> (try split at h) <;> first | rfl | omega

/- After the initial common marked reading, the two positions t and
   n-P+t observe blanks until the final tick. The second ends at n-P. -/
private theorem collision_tail {n P t : Nat} {M : List Nat}
    (hn : 2 * P < n) (gap : ∀ x ∈ M, x = 0 ∨ (P ≤ x ∧ x + P ≤ n))
    (ht : t < P) (p : Policy t) (h : run n M.contains t p t = 0) :
    run n M.contains t p (n-P+t) = n-P := by
  induction t with
  | zero => rfl
  | succ t ih =>
    have blank : M.contains (t+1) = false := by
      have absent : t+1 ∉ M := fun a => by have := gap _ a; omega
      simp [absent]
    have other : M.contains (n-P+(t+1)) = false := by
      have absent : n-P+(t+1) ∉ M := fun a => by have := gap _ a; omega
      simp [absent]
    simp only [run, blank] at h
    have move := forced_ccw (by omega) (distance_bound h)
    simp [move, step] at h
    simp only [run, other, move]
    rw [show step n .ccw (n-P+(t+1)) = n-P+t by simp only [step]; split <;> omega]
    exact ih (by omega) (p false).2 h

theorem collision {n P : Nat} {M : List Nat} (hp : 1 ≤ P) (hn : 2*P < n)
    (h0 : 0 ∈ M) (hP : P ∈ M) (gap : ∀ x ∈ M, x = 0 ∨ (P ≤ x ∧ x + P ≤ n))
    (p : Policy P) (runP : run n M.contains P p P = 0)
    (run0 : run n M.contains P p 0 = 0) : False := by
  cases P with
  | zero => omega
  | succ t =>
    simp only [run, List.contains_iff_mem.mpr hP] at runP
    have move := forced_ccw hn (distance_bound runP)
    simp [move, step] at runP
    simp [run, h0, move, step] at run0
    have ends := collision_tail hn gap (Nat.lt_succ_self t) (p true).2 runP
    rw [show n-(t+1)+t = n-1 by omega] at ends
    omega

#print axioms Rotary.collision

end Rotary
