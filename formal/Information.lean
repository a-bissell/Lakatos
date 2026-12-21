import Sound
import Certificate
import Physical

namespace Penalty

theorem initial : Fits (Cert.tab.get 1127) 0 0 0 := by
  refine ⟨rfl,⟨fun _ => rfl,fun _ => rfl⟩,⟨fun _ => rfl,fun _ => rfl⟩,
    ⟨fun _ => rfl,fun _ => rfl⟩,fun h => False.elim (h rfl)⟩

theorem exactDepths {k m : Nat} (hk : 3 ≤ k) (eq : 3^k = 2*m+1) :
    Minimum (Full m) (2*k+1) ∧ Minimum (Reports m) (3*k+1) :=
  depths_of_full hk eq (upper Cert.checked 1127 initial hk eq)

theorem family (k : Nat) (hk : 3 ≤ k) :
    ∃ m, 3^k = 2*m+1 ∧ Minimum (Full m) (2*k+1) ∧ Minimum (Reports m) (3*k+1) := by
  have odd : 3^k%2 = 1 := by
    clear hk
    induction k with
    | zero => decide
    | succ k ih => rw [Nat.pow_succ]; omega
  have eq : 3^k = 2*(3^k/2)+1 := by omega
  exact ⟨_,eq,exactDepths hk eq⟩

theorem unbounded (bound : Nat) :
    ∃ m F R, Minimum (Full m) F ∧ Minimum (Reports m) R ∧ bound < R-F := by
  obtain ⟨m,_,f,r⟩ := family (bound+3) (by omega)
  exact ⟨m,_,_,f,r,by omega⟩

theorem physicalDepths {k m : Nat} (hk : 3 ≤ k) (eq : 3^k = 2*m+1) :
    Minimum (physicalFull m) (2*k+1) ∧ Minimum (physicalReports m) (3*k+1) ∧
    Minimum (fun n => 6*m ≤ 3^n) (k+1) := by
  rw [fullEq,reportEq]
  have H := exactDepths hk eq
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  refine ⟨H.1,H.2,?_,?_⟩
  · change 6*m ≤ 3^(k+1)
    rw [Nat.pow_succ]; omega
  · intro n h
    apply Nat.le_of_not_gt
    intro lt
    have := Nat.pow_le_pow_right (by decide : 0 < 3) (show n ≤ k by omega)
    omega

theorem sharpFamily (k : Nat) (hk : 3 ≤ k) :
    ∃ m F R L, 6*m = 3*(3^k-1) ∧
      Minimum (physicalFull m) F ∧ Minimum (physicalReports m) R ∧
      Minimum (fun n => 6*m ≤ 3^n) L ∧
      F = 2*k+1 ∧ R = 3*k+1 ∧ R-F = k ∧ R-F = L-1 := by
  obtain ⟨m,eq,_⟩ := family k hk
  obtain ⟨f,r,l⟩ := physicalDepths hk eq
  exact ⟨m,_,_,_,by omega,f,r,l,rfl,rfl,by omega,by omega⟩

theorem physicalUnbounded (bound : Nat) :
    ∃ m F R, Minimum (physicalFull m) F ∧ Minimum (physicalReports m) R ∧ bound < R-F := by
  simp only [fullEq,reportEq]
  exact unbounded bound

#print axioms legal_iff_order
#print axioms physicalDepths
#print axioms sharpFamily
#print axioms physicalUnbounded
#print axioms exactDepths
#print axioms family
#print axioms unbounded

end Penalty
