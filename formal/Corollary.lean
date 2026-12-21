import General
import Targets

namespace Penalty.Game

-- A reports-only lower bound propagates back to every reveal time.
theorem delayBound (g : Game) {k L : Nat} (size : g.b*g.q ≤ g.b^(k+1))
    (lower : ∀ t, g.reports t → L+k ≤ t) {r t : Nat} (w : g.D r t) :
    L+min r k ≤ t := by
  have p := Nat.pow_le_pow_right (by have := g.many; omega : 0 < g.b)
    (show k+1 ≤ max r k + 1 by omega)
  have := lower _ ((g.endpoint (Nat.le_trans size p)).mp
    (g.later w (Nat.le_max_left r k)))
  omega

end Penalty.Game

namespace Penalty.Targets

def three (m A B : Nat) (pos : 0 < m) : Game :=
  ⟨3,2*m,A,B,by decide,by omega⟩

-- Restrict a whole pile permutation to the two reported labels.
theorem toPhysical {m A B t : Nat} {pos : 0 < m} {S : Belief}
    (w : (three m A B pos).win t t S) : Physical A B m t S := by
  induction t generalizing S with
  | zero => exact w
  | succ t ih =>
    intro i j hi hj
    obtain ⟨p,h⟩ := w i j hi hj
    refine ⟨p.val i,p.val j,⟨p.property.1 i hi,p.property.1 j hj,
      congrArg p.val,p.property.2.1 i j hi hj⟩,?_⟩
    have same : (three m A B pos).child S i j p = update m S i j (p.val i) (p.val j) := by
      funext u v
      apply propext
      simp only [Game.child,Game.move,three,update,deal]
      constructor <;> rintro ⟨x,y,s,rfl,rfl,rfl,rfl⟩ <;> exact ⟨x,y,s,rfl,rfl,rfl,rfl⟩
    rw [same] at h
    exact ih h

theorem disclosureLower {m A B k : Nat} (hk : 3 ≤ k) (eq : 3^k = 2*m+1)
    (far : Far m (3^k) A B) (pos : 0 < m) :
    let g := three m A B pos
    (∀ r t, g.D r t → 2*k+1+min r k ≤ t) ∧
    (g.D 0 (2*k+1) → ∀ r, Minimum (g.D r) (2*k+1+min r k)) := by
  let g := three m A B pos
  have size : g.b*g.q ≤ g.b^(k+1) := by
    change 3*(2*m) ≤ 3^(k+1)
    rw [Nat.pow_succ]; omega
  have lower : ∀ t, g.reports t → 2*k+1+k ≤ t := by
    intro t h
    have w : physicalReports A B m t := by
      unfold physicalReports
      rw [show 6*m=3*(2*m) by omega]
      exact toPhysical (pos := pos) h
    have := (lowerBounds hk eq far).2 t w
    omega
  have bound : ∀ r t, g.D r t → 2*k+1+min r k ≤ t :=
    fun _ _ w => g.delayBound size lower w
  refine ⟨bound,?_⟩
  intro f r
  refine ⟨?_,bound r⟩
  by_cases le : r ≤ k
  · rw [Nat.min_eq_left le]
    simpa using g.later f (Nat.zero_le r)
  · rw [Nat.min_eq_right (by omega : k ≤ r)]
    apply g.ignore _ r
    apply (g.endpoint size).mp
    simpa using g.later f (Nat.zero_le k)

#print axioms disclosureLower
end Penalty.Targets
