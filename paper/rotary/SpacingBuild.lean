import Spacing

/-!
Existence of marker layouts via geometrically growing initial gaps.
The general construction uses three more gaps, selected by an offset
table. The sharp family only needs two.
-/

namespace Rotary

/- The dyadic prefix ends at radius 2^j−1. It uses distinct powers,
   each at most 2^(j−1). Any legal suffix at that radius can follow it. -/
private theorem dyadicPrefix {m e j : Nat} (he : e ≤ 1) (hj : e ≤ j) (hm : 2 * 2^j ≤ m) :
    ∃ ps : List Nat, ps.length + e = j ∧ ps.Nodup ∧
      (∀ p ∈ ps, 2*p ≤ 2^j ∧ (p ≤ 4 ∨ p%8 = 0)) ∧
      ∀ tail, Legal m (2^j-1) tail → Legal m e (ps ++ tail) := by
  induction hj with
  | refl =>
    have eq : 2^e - 1 = e := by
      have ee : e = 0 ∨ e = 1 := by omega
      rcases ee with rfl | rfl <;> decide
    refine ⟨[], by simp, by simp, by simp, ?_⟩
    intro tail h
    rw [eq] at h
    exact h
  | @step j hj ih =>
    have pow : 2^(j+1) = 2^j * 2 := Nat.pow_succ _ _
    have pos : 0 < 2^j := Nat.pow_pos (by decide)
    have mod8 : 2^j ≤ 4 ∨ 2^j % 8 = 0 := by
      rcases Nat.lt_or_ge j 3 with lt | ge
      · exact .inl (Nat.pow_le_pow_right (i := j) (j := 2) (by decide) (by omega))
      · exact .inr (Nat.mod_eq_zero_of_dvd (Nat.pow_dvd_pow 2 ge))
    obtain ⟨ps, len, nd, mem, legal⟩ := ih (by omega)
    refine ⟨ps ++ [2^j], ?_, ?_, ?_, ?_⟩
    · simp only [List.length_append, List.length_singleton]
      omega
    · refine List.nodup_append.mpr ⟨nd, by simp, ?_⟩
      intro a ha b hb
      have := (mem a ha).1
      have := List.mem_singleton.mp hb
      omega
    · intro p hp
      rcases List.mem_append.mp hp with used | added
      · obtain ⟨bound, good⟩ := mem p used
        exact ⟨by omega, good⟩
      · rw [List.mem_singleton.mp added]
        exact ⟨by omega, mod8⟩
    · intro tail h
      rw [List.append_assoc]
      apply legal
      change Legal m (2^j-1) (2^j :: tail)
      rw [Legal]
      refine ⟨pos, by omega, by omega, ?_⟩
      rw [show 2^j - 1 + 2^j = 2^(j+1) - 1 by omega]
      exact h

/- With h ≥ 11 all candidate gaps are at least 6. Earlier gaps of this size
   are divisible by 8. Pick a row of the offset table avoiding that residue. -/
private theorem threeOffsets {h v : Nat} (hh : 11 ≤ h) (hv : v ≤ 2) :
    ∃ a b c : Nat, 6 ≤ a ∧ a < b ∧ b < c ∧ a ≤ h ∧ c ≤ h + 5 ∧
      a + b + c = 3*h + v ∧ a%8 ≠ 0 ∧ b%8 ≠ 0 ∧ c%8 ≠ 0 := by
  have casesV : v = 0 ∨ v = 1 ∨ v = 2 := by omega
  rcases casesV with rfl | rfl | rfl
  · by_cases t : (h-4)%8 ≠ 0 ∧ h%8 ≠ 0 ∧ (h+4)%8 ≠ 0
    · exact ⟨h-4, h, h+4, by omega⟩
    by_cases u : (h-3)%8 ≠ 0 ∧ (h+1)%8 ≠ 0 ∧ (h+2)%8 ≠ 0
    · exact ⟨h-3, h+1, h+2, by omega⟩
    · exact ⟨h-2, h-1, h+3, by omega⟩
  · by_cases t : (h-5)%8 ≠ 0 ∧ (h+1)%8 ≠ 0 ∧ (h+5)%8 ≠ 0
    · exact ⟨h-5, h+1, h+5, by omega⟩
    by_cases u : (h-4)%8 ≠ 0 ∧ (h+2)%8 ≠ 0 ∧ (h+3)%8 ≠ 0
    · exact ⟨h-4, h+2, h+3, by omega⟩
    · exact ⟨h-3, h, h+4, by omega⟩
  · by_cases t : (h-5)%8 ≠ 0 ∧ (h+2)%8 ≠ 0 ∧ (h+5)%8 ≠ 0
    · exact ⟨h-5, h+2, h+5, by omega⟩
    by_cases u : (h-3)%8 ≠ 0 ∧ (h+1)%8 ≠ 0 ∧ (h+4)%8 ≠ 0
    · exact ⟨h-3, h+1, h+4, by omega⟩
    · exact ⟨h-1, h, h+3, by omega⟩

/-- General upper bound. The prefix ends at 2^(d−1)−1, leaving three gaps. -/
theorem large_gaps {m e d : Nat} (hm : 64 ≤ m) (he : e ≤ 1)
    (lo : 2^d ≤ m) (hi : m < 2^(d+1)) :
    ∃ ps, Spaced m e ps ∧ ps.length + e ≤ d + 2 := by
  have hd : 6 ≤ d := by
    apply Nat.le_of_not_lt
    intro h
    have ub : 2^(d+1) ≤ 64 := Nat.pow_le_pow_right (j := 6) (by decide) (by omega)
    omega
  let j := d-1
  have dj : j+1 = d := by omega
  have djpow : 2^d = 2^j * 2 := dj ▸ Nat.pow_succ 2 j
  rw [Nat.pow_succ] at hi
  have big : 32 ≤ 2^j := Nat.pow_le_pow_right (n := 2) (i := 5) (j := j) (by decide) (by omega)
  obtain ⟨ps, len, nd, mem, legal⟩ :=
    dyadicPrefix (m := m) he (show e ≤ j by omega) (by omega)
  let S := m - 2^j + 1
  let h := S / 3
  have hlo : 11 ≤ h := by omega
  have hhi : h ≤ 2^j := by omega
  obtain ⟨a,b,c, ha, hab, hbc, ah, ch, sum, ma, mb, mc⟩ :=
    threeOffsets (h := h) (v := S%3) hlo (by omega)
  refine ⟨ps ++ [a,b,c], ⟨?_, ?_⟩, ?_⟩
  · refine List.nodup_append.mpr ⟨nd, ?_, ?_⟩
    · simp
      omega
    · intro x hx y hy
      obtain ⟨_, good⟩ := mem x hx
      simp at hy
      omega
  · apply legal
    simp only [Legal]
    omega
  · simp only [List.length_append, List.length_cons, List.length_nil]
    omega

/-- On the infinite family m = 3·2^d−6, two final gaps suffice. -/
theorem sparse_family {d e : Nat} (hd : 4 ≤ d) (he : e ≤ 1) :
    ∃ ps, Spaced (3*2^d-6) e ps ∧ ps.length + e ≤ d + 2 := by
  have big : 16 ≤ 2^d := Nat.pow_le_pow_right (n := 2) (by decide) hd
  obtain ⟨ps, len, nd, mem, legal⟩ := dyadicPrefix (m := 3*2^d-6) he
    (show e ≤ d by omega) (by omega)
  refine ⟨ps ++ [2^d-3, 2^d-2], ⟨?_, ?_⟩, ?_⟩
  · refine List.nodup_append.mpr ⟨nd, ?_, ?_⟩
    · simp
      omega
    · intro x hx y hy
      have := (mem x hx).1
      simp at hy
      omega
  · apply legal
    simp only [Legal]
    omega
  · simp only [List.length_append, List.length_cons, List.length_nil]
    omega

end Rotary
