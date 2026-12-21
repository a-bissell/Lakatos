import Blank
import Collision

namespace Rotary

variable {n m e j : Nat} {M : List Nat} {z : Nat → Int}

private theorem slot_small {x : Int} (lo : 0 ≤ x) (hi : x < n) :
    (slot n x : Int) = x := by
  rw [slot, Int.emod_eq_of_lt lo hi, Int.toNat_of_nonneg lo]

private theorem slot_end (n : Nat) : slot n n = 0 := by
  rw [slot, Int.emod_self]
  rfl

/- Under monotone motion a compulsory detection before tick t places
   a mark in the consecutive interval from y through y+t−1. -/
private theorem mark_between (hn : n + e = 2*m + 1) (h : Blank n m e M z)
    (mono : ∀ i : Nat, i < m → z i = (i : Int)) {y t : Nat}
    (h1 : 1 ≤ t) (ht : t < m) (lo : m+1 ≤ y+2*t) (hi : y+e ≤ m) :
    ∃ x ∈ M, y ≤ x ∧ x < y+t := by
  have zt := mono t ht
  obtain ⟨i, hi', lit⟩ := h.cover t h1 (by omega) y (by omega) (by omega)
  rw [mono i (by omega)] at lit
  have := slot_small (n := n) (x := (y : Int) + i) (by omega) (by omega)
  exact ⟨_, lit, by omega, by omega⟩

/- One distinct witness in each dyadic interval. For odd rings the
   initial radius zero is an additional witness. -/
private theorem mark_prefix (hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m + 1)
    (h : Blank n m e M z) (mono : ∀ i : Nat, i < m → z i = (i : Int))
    (d : Nat) (hd : 2^d ≤ m + 1) :
    ∃ S : List Nat, S ⊆ M ∧ S.Nodup ∧ S.length + e = d+1 ∧
      ∀ x ∈ S, m+1 ≤ x + 2^d ∧ x + e ≤ m := by
  induction d with
  | zero =>
    have casesE : e = 0 ∨ e = 1 := by omega
    rcases casesE with rfl | rfl
    · obtain ⟨x, hx, lo, hi⟩ := mark_between hn h mono (y := m) (t := 1)
        (by omega) (by omega) (by omega) (by omega)
      have eq : x = m := by omega
      subst x
      exact ⟨[m], by simp [hx], by simp, rfl, by simp⟩
    · exact ⟨[], by simp, by simp, rfl, by simp⟩
  | succ d ih =>
    rw [Nat.pow_succ] at hd
    have pos : 0 < 2^d := Nat.pow_pos (by decide)
    obtain ⟨S, sub, nd, len, bounds⟩ := ih (by omega)
    obtain ⟨x, hx, lo, hi⟩ := mark_between hn h mono (y := m + 1 - 2*2^d) (t := 2^d)
      (by omega) (by omega) (by omega) (by omega)
    have fresh : x ∉ S := by
      intro mem
      have := bounds x mem
      omega
    refine ⟨x :: S, List.cons_subset.mpr ⟨hx, sub⟩, List.nodup_cons.mpr ⟨fresh, nd⟩,
      by rw [List.length_cons]; omega, ?_⟩
    intro y hy
    rw [Nat.pow_succ]
    rcases List.mem_cons.mp hy with rfl | mem
    · omega
    · have := bounds y mem
      omega

private theorem saturates {S : List Nat} (sub : S ⊆ M) (nd : S.Nodup)
    (len : M.length ≤ S.length) : M ⊆ S := by
  intro x hx
  apply Classical.byContradiction
  intro fresh
  have d : (x :: S).Nodup := List.nodup_cons.mpr ⟨fresh, nd⟩
  have := d.length_le_of_subset (List.cons_subset.mpr ⟨hx, sub⟩)
  rw [List.length_cons] at this
  omega

private theorem adjacent {x : Int} (hn : 2 ≤ n) (a : slot n x = 0)
    (b : slot n (x+1) = 0) : False := by
  have eq : x % (n : Int) = 0 := by
    have := Int.emod_nonneg x (b := (n : Int)) (by omega)
    have := Int.toNat_eq_zero.mp a
    omega
  have one : (1 : Int) % n = 1 := Int.emod_eq_of_lt (by decide) (by omega)
  rw [slot, Int.add_emod, eq, one, Int.zero_add, one] at b
  contradiction

/- If home is unmarked, the two starts just above all the possible
   marked slots each receive m blank observations and cannot both home. -/
private theorem forced_home (hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m + 1)
    (h : Blank n m e M z) (mono : ∀ i : Nat, i < m → z i = (i : Int))
    (bounds : ∀ x ∈ M, x + e ≤ m) : 0 ∈ M := by
  apply Classical.byContradiction
  intro noHome
  let y := (m : Int) - e + 1
  have allBlank : ∀ u : Int, y ≤ u → u ≤ y+1 → slot n (u + z m) = 0 := by
    intro u lo hi
    have suffix := h.suffix m (by omega)
    rw [Nat.sub_self] at suffix
    obtain ⟨p, hp⟩ := suffix
    apply hp u
    intro i hi' lit
    unfold Lit at lit
    rw [mono i hi'] at lit
    by_cases near : u + (i : Int) < n
    · have := slot_small (by omega) near
      have := bounds _ lit
      omega
    · rw [show u + (i : Int) = n by omega, slot_end] at lit
      exact noHome lit
  have a := allBlank y (by omega) (by omega)
  have b := allBlank (y+1) (by omega) (by omega)
  rw [show y+1+z m = y+z m+1 by omega] at b
  exact adjacent (by omega) a b

/-- The all-blank trajectory cannot move monotonically in the positive
    direction up to the last observation on the upper-endpoint family. -/
theorem sharp_plus (hj : 3 ≤ j) (hm : m + 1 = 2^j) (he : e ≤ 1)
    (hn : n + e = 2*m + 1) (h : Blank n m e M z)
    (mono : ∀ i : Nat, i < m → z i = (i : Int)) (hk : M.length + e ≤ j + 1) : False := by
  let P := 2^(j-1)
  have hp : 4 ≤ P := Nat.pow_le_pow_right (n := 2) (i := 2) (j := j-1)
    (by decide) (by omega)
  have pow : m+1 = P*2 := by
    rw [hm, show j = (j-1)+1 by omega, Nat.pow_succ]
  obtain ⟨S, sub, nd, len, bounds⟩ := mark_prefix (by omega) he hn h mono j (by omega)
  have full := saturates sub nd (by omega)
  have home := forced_home (by omega) he hn h mono (fun x hx => (bounds _ (full hx)).2)
  -- Replacing the last dyadic witness by home exhausts the available marks.
  obtain ⟨T, subT, ndT, lenT, boundsT⟩ :=
    mark_prefix (by omega) he hn h mono (j-1) (by omega)
  have fresh : 0 ∉ T := by
    intro mem
    have := boundsT 0 mem
    omega
  have fullT : M ⊆ 0 :: T := saturates (List.cons_subset.mpr ⟨home, subT⟩)
    (List.nodup_cons.mpr ⟨fresh, ndT⟩) (by rw [List.length_cons]; omega)
  have gap : ∀ x ∈ M, x = 0 ∨ (P ≤ x ∧ x + P ≤ n) := by
    intro x hx
    rcases List.mem_cons.mp (fullT hx) with eq | mem
    · exact .inl eq
    · have := boundsT x mem
      omega
  have markP : P ∈ M := by
    obtain ⟨x, hx, lo, hi⟩ := mark_between hn h mono (t := P) (y := 1)
      (by omega) (by omega) (by omega) (by omega)
    have := gap x hx
    rwa [show P = x by omega]
  -- Starts 1 and n−P+1 both reach a first mark after P−1 blank reports.
  have suffix := h.suffix (P-1) (by omega)
  rw [show m-(P-1) = P by omega] at suffix
  obtain ⟨p, runAt⟩ := suffix
  have last := mono (P-1) (by omega)
  have runP : run n M.contains P p P = 0 := by
    have eq : slot n (1 + z (P-1)) = P := by
      have := slot_small (n := n) (x := 1 + z (P-1)) (by omega) (by omega)
      omega
    have res := runAt 1
    rw [eq] at res
    apply res
    intro i hi lit
    have := mono i (by omega)
    have := slot_small (n := n) (x := 1 + z i) (by omega) (by omega)
    have := gap _ lit
    omega
  have run0 : run n M.contains P p 0 = 0 := by
    let y := (n : Int) - P + 1
    have eq : slot n (y + z (P-1)) = 0 := by
      rw [show y + z (P-1) = n by omega, slot_end]
    have res := runAt y
    rw [eq] at res
    apply res
    intro i hi lit
    have := mono i (by omega)
    have := slot_small (n := n) (x := y + z i) (by omega) (by omega)
    have := gap _ lit
    omega
  exact collision (by omega) (by omega) home markP gap p runP run0

end Rotary
