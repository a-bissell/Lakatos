import MarkerLower
import MarkerUpper
import SharpPlus
import Mirror

/-!
# The general marker theorem for rotary homing

A layout has distinct marked detents in range and a policy reaching home
by the diameter deadline from every start. A minimum includes a witness.
For n ≥ 3, the paper's ceiling log₂(m+1) is the least r with m < 2^r.
We use the equivalent floor log₂(m) + 1 in the executable budget.
-/
namespace Rotary

theorem budget_iff {n r : Nat} (hn : 3 ≤ n) :
    budget n ≤ r + n%2 ↔ n/2 + 1 ≤ 2^r := by
  have log := Nat.log2_lt (n:=n/2) (k:=r) (by omega)
  unfold budget
  omega

theorem deadline_iff {n : Nat} (hn : 3 ≤ n) :
    (∃ M, Layout n M) ↔ n ∉ [3,5,7,9] := by
  constructor
  · rintro ⟨M,_,_,wins⟩ excluded
    have := odd_exclusions excluded M.contains wins
    omega
  · intro ok
    obtain ⟨M,layout,_⟩ := marker_upper hn ok
    exact ⟨M,layout⟩

private theorem floor_bound {n : Nat} (hn : 3 ≤ n) (M : List Nat) (h : Layout n M) :
    budget n ≤ M.length := marker_lower hn h.2.2

/-- The minimum is one of two consecutive integers at every admissible size. -/
theorem marker_bounds {n : Nat} (hn : 3 ≤ n) (ok : n ∉ [3,5,7,9]) :
    Minimum n (budget n) ∨ Minimum n (budget n + 1) := by
  by_cases hit : ∃ M, Layout n M ∧ M.length = budget n
  · exact .inl ⟨hit, floor_bound hn⟩
  have strict : ∀ M, Layout n M → budget n + 1 ≤ M.length := by
    intro M h
    have := floor_bound hn M h
    have ne : M.length ≠ budget n := fun eq => hit ⟨M,h,eq⟩
    omega
  obtain ⟨M,h,ub⟩ := marker_upper hn ok
  exact .inr ⟨⟨M,h,Nat.le_antisymm ub (strict M h)⟩,strict⟩

/-- Diameter 3·2^d − 6 attains the lower endpoint, in both parities. -/
theorem lower_endpoint {n d : Nat} (hd : 4 ≤ d) (hs : n/2 = 3*2^d-6) :
    Minimum n (budget n) := by
  have big : 16 ≤ 2^d := Nat.pow_le_pow_right (n:=2) (by decide) hd
  have hn : 3 ≤ n := by omega
  obtain ⟨M,h,ub⟩ := low_family_layout hd hs
  exact ⟨⟨M,h,Nat.le_antisymm ub (floor_bound hn M h)⟩,floor_bound hn⟩

/-- Diameter 2^j − 1 requires the extra mark, in both parities. -/
theorem upper_endpoint {n j : Nat} (hj : 3 ≤ j) (hs : n/2+1 = 2^j) :
    Minimum n (budget n + 1) := by
  have big : 8 ≤ 2^j := Nat.pow_le_pow_right (n:=2) (by decide) hj
  have hn : 3 ≤ n := by omega
  have ok : n ∉ [3,5,7,9] := by simp; omega
  rcases marker_bounds hn ok with ⟨⟨M,layout,count⟩,_⟩ | done
  · exfalso
    let e := 1 - n%2
    have he : e ≤ 1 := by omega
    have eq : n + e = 2*(n/2)+1 := by omega
    have ub := (budget_iff (r:=j) hn).mpr (by omega)
    have hk : M.length + e ≤ j+1 := by omega
    have pow : 2^(M.length-1+e) ≤ n/2+1 := by
      rw [hs]
      apply Nat.pow_le_pow_right (by decide)
      omega
    obtain ⟨z,h⟩ := blank_path (by omega) he eq layout.2.2
    rcases (blank_budget (by omega) he eq h pow).2 with pos|neg
    · exact sharp_plus hj hs he eq h pos hk
    · obtain ⟨R,len,rev⟩ := mirror_blank eq (by omega) h
      apply sharp_plus hj hs he eq rev _ (by omega)
      intro i hi
      rw [neg i hi, Int.neg_neg]
  · exact done

/-- For either parity there are arbitrarily large wheels at each endpoint. -/
theorem endpoints_unbounded (p : Nat) (hp : p ≤ 1) (limit : Nat) :
    (∃ n, limit < n ∧ n%2 = p ∧ Minimum n (budget n)) ∧
    (∃ n, limit < n ∧ n%2 = p ∧ Minimum n (budget n + 1)) := by
  let d := limit + 4
  have hd : 4 ≤ d := by omega
  have big := Nat.lt_two_pow_self (n:=d)
  constructor
  · exact ⟨2*(3*2^d-6)+p,by omega,by omega,lower_endpoint hd (by omega)⟩
  · exact ⟨2*(2^d-1)+p,by omega,by omega,upper_endpoint (j:=d) (by omega) (by omega)⟩

#print axioms Rotary.budget_iff
#print axioms Rotary.deadline_iff
#print axioms Rotary.marker_bounds
#print axioms Rotary.lower_endpoint
#print axioms Rotary.upper_endpoint
#print axioms Rotary.endpoints_unbounded

end Rotary
