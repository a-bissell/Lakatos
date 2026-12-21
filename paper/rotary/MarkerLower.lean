import BlankPath

/-! An interval version of the marker lower bound, without sorting cyclic
gaps. Starting with one forced mark, enlarge its lifted interval by one
new mark at a time. The next forced arc contains the first mark, so the
first uncovered slot gives a nearby mark, even across the seam at zero. -/
namespace Rotary

/-- A widest possible blank walk has no reversals or pauses before the
last observation. The final command need not be in the same direction. -/
def Straight (m : Nat) (z : Nat → Int) : Prop :=
  (∀ i : Nat, i < m → z i = (i : Int)) ∨ (∀ i : Nat, i < m → z i = -(i : Int))

private theorem wide_walk {n m e : Nat} {M : List Nat} {z : Nat → Int}
    (h : Blank n m e M z) {i j : Nat} (hi : i < m) (hj : j < m)
    (wide : (m : Int) - 1 ≤ z j - z i) : Straight m z := by
  by_cases order : i ≤ j
  · have := h.lip i j order (by omega)
    have eq : i = 0 := by omega
    have endj : j + 1 = m := by omega
    rw [eq, h.zero] at wide
    left
    intro k hk
    have hk' : k ≤ j := by omega
    have f := h.lip 0 k (by omega) (by omega)
    have g := h.lip k j hk' (by omega)
    rw [h.zero] at f
    omega
  · have := h.lip j i (by omega) (by omega)
    have eq : j = 0 := by omega
    have endi : i + 1 = m := by omega
    rw [eq, h.zero] at wide
    right
    intro k hk
    have hk' : k ≤ i := by omega
    have f := h.lip 0 k (by omega) (by omega)
    have g := h.lip k i hk' (by omega)
    rw [h.zero] at f
    omega

private theorem extremes (z : Nat → Int) (t : Nat) (ht : 1 ≤ t) :
    ∃ i j : Nat, i < t ∧ j < t ∧ ∀ k, k < t → z i ≤ z k ∧ z k ≤ z j := by
  induction t with
  | zero => omega
  | succ t ih =>
    by_cases a : t = 0
    · subst t
      exact ⟨0, 0, by omega, by omega, fun k hk => by rw [show k = 0 by omega]; omega⟩
    obtain ⟨i,j,hi,hj,all⟩ := ih (by omega)
    let u := if z t < z i then t else i
    let v := if z j < z t then t else j
    have left : z u ≤ z t ∧ z u ≤ z i := by unfold u; split <;> omega
    have right : z t ≤ z v ∧ z j ≤ z v := by unfold v; split <;> omega
    refine ⟨u,v,by unfold u; split <;> omega,by unfold v; split <;> omega, ?_⟩
    intro k hk
    by_cases eq : k = t
    · subst k; omega
    have := all k (by omega)
    omega

private theorem different_slots {x y : Int} {n : Nat}
    (lo : x < y) (hi : y < x + n) : slot n x ≠ slot n y := by
  intro eq
  unfold slot at eq
  have hn : (n : Int) ≠ 0 := by omega
  have a := Int.emod_nonneg x hn
  have b := Int.emod_nonneg y hn
  have heq : y % (n : Int) = x % (n : Int) := by omega
  have hd := Int.emod_eq_emod_iff_emod_sub_eq_zero.mp heq
  rw [Int.emod_eq_of_lt (by omega) (by omega)] at hd
  omega

/-- If the current span is short, force a new mark whose addition costs
at most span + e + 1. At equality a bent walk also forces a new mark. -/
private theorem grow {n m e : Nat} {M : List Nat} {z : Nat → Int}
    (h : Blank n m e M z) (he : e ≤ 1) {a b : Int}
    (left : a ≤ (m : Int) - z 1) (right : (m : Int) - z 1 ≤ b)
    (short : b-a+e ≤ (m : Int))
    (extra : b-a+e < (m : Int) ∨ ¬ Straight m z) (hm : 1 ≤ m) :
    ∃ v : Int, Lit n M v ∧ (v < a ∨ b < v) ∧
        max b v - min a v ≤ b-a + m ∧ max b v - min a v ≤ 2*(b-a) + e + 1 := by
  let t := min m ((b-a).toNat + e + 1)
  have ht : 1 ≤ t := by omega
  have tm : t ≤ m := by omega
  obtain ⟨i,j,hi,hj,all⟩ := extremes z t ht
  have width : z j - z i < (t : Int) := by
    by_cases ord : i ≤ j
    · have := h.lip i j ord (by omega); omega
    · have := h.lip j i (by omega) (by omega); omega
  have narrow : (b-a) + (z j-z i) < 2*(t : Int) - e - 1 := by
    apply Classical.byContradiction
    intro bad
    have rigid := wide_walk h (i := i) (j := j) (by omega) (by omega) (by omega)
    have := extra.resolve_right (fun no => no rigid)
    omega
  have hz := all 0 (by omega)
  rw [h.zero] at hz
  have anchor := h.lip 1 t ht tm
  -- The first forced mark lies in the forbidden arc at every prefix.
  have witness : ∃ y : Int, (m : Int) - t + 1 ≤ y + z t ∧
      y + z t ≤ (m : Int) + t - e ∧ (y = a - z j - 1 ∨ y = b - z i + 1) := by
    by_cases l : (m : Int) - t + 1 ≤ a - z j - 1 + z t
    · exact ⟨a-z j-1,l,by omega,.inl rfl⟩
    · exact ⟨b-z i+1,by omega,by omega,.inr rfl⟩
  obtain ⟨y,y1,y2,edge⟩ := witness
  obtain ⟨k,hk,lit⟩ := h.cover t ht tm y y1 y2
  have := all k hk
  refine ⟨y + z k,lit,by omega,?_,?_⟩ <;> omega

/-- The interval after selecting r distinct marks has width at most
2^(r-1+e) - e - 1. If even the full list barely suffices, the blank
walk must already have attained maximum spread. -/
theorem blank_budget {n m e : Nat} {M : List Nat} {z : Nat → Int}
    (hm : 1 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m+1) (h : Blank n m e M z)
    (lim : 2^(M.length - 1 + e) ≤ m+1) :
    2^(M.length - 1 + e) = m+1 ∧ Straight m z := by
  apply Classical.byContradiction
  intro bad
  let c : Int := (m : Int) - z 1
  obtain ⟨i,hi,hit⟩ := h.cover 1 (by omega) hm c (by omega) (by omega)
  rw [show i = 0 by omega,h.zero,Int.add_zero] at hit
  change slot n c ∈ M at hit
  have impossible : ∀ fuel : Nat, ∀ (S : List Nat) (a b : Int),
      S.Nodup → S ⊆ M → 1 ≤ S.length → M.length ≤ S.length + fuel →
      a ≤ c → c ≤ b → (∀ x ∈ S, ∃ y : Int, a ≤ y ∧ y ≤ b ∧ slot n y = x) →
      b-a+1+e ≤ ((2^(S.length - 1 + e) : Nat) : Int) → False := by
    intro fuel
    induction fuel using Nat.strongRecOn with
    | ind fuel ih =>
      intro S a b nd sub pos remaining left right lifts span
      have len := nd.length_le_of_subset sub
      have ub := Nat.pow_le_pow_right (n:=2) (i:=S.length-1+e) (j:=M.length-1+e)
          (by decide) (by omega)
      have short : b-a+e ≤ (m : Int) := by omega
      have extra : b-a+e < (m : Int) ∨ ¬ Straight m z := by
        by_cases straight : Straight m z
        · left
          have ne : 2^(M.length-1+e) ≠ m+1 := fun eq => bad ⟨eq,straight⟩
          omega
        · exact .inr straight
      obtain ⟨v,hv,out,sz,ns⟩ := grow h he left right short extra hm
      have fresh : slot n v ∉ S := by
        intro hx
        obtain ⟨y,y1,y2,eq⟩ := lifts _ hx
        rcases out with l|r
        · exact different_slots (x:=v) (y:=y) (n:=n) (by omega) (by omega) eq.symm
        · exact different_slots (x:=y) (y:=v) (n:=n) (by omega) (by omega) eq
      have nd' := List.nodup_cons.mpr ⟨fresh, nd⟩
      have sub' : slot n v :: S ⊆ M := List.cons_subset.mpr ⟨hv, sub⟩
      have len' := nd'.length_le_of_subset sub'
      rw [List.length_cons] at len'
      apply ih (fuel-1) (by omega) (slot n v::S) (min a v) (max b v) nd' sub'
        (by rw [List.length_cons]; omega) (by rw [List.length_cons]; omega)
        (by omega) (by omega)
      · intro x hx
        rcases List.mem_cons.mp hx with eq|mem
        · exact ⟨v, by omega, by omega, eq.symm⟩
        · obtain ⟨y,y1,y2,eq⟩ := lifts x mem
          exact ⟨y,by omega,by omega,eq⟩
      · rw [List.length_cons, show S.length+1-1+e = S.length-1+e+1 by omega, Nat.pow_succ]
        omega
  apply impossible M.length [slot n c] c c (by simp) (by simpa using hit)
    (by simp) (by simp) (by omega) (by omega)
  · intro x hx
    exact ⟨c,by omega,by omega,(List.mem_singleton.mp hx).symm⟩
  · have eh : e = 0 ∨ e = 1 := by omega
    rcases eh with rfl|rfl <;> simp

/-- Any deadline controller, including a history-dependent controller
that may wait or reverse direction, needs at least this many marks. -/
theorem marker_lower {n : Nat} {M : List Nat} (hn : 3 ≤ n)
    (h : feasible n M (n/2)) : (n/2).log2 + 1 + n%2 ≤ M.length := by
  let e := 1 - n%2
  have le : e ≤ 1 := by omega
  have eq : n + e = 2*(n/2)+1 := by omega
  have pos : 0 < M.length := by
    have b := mark_lower h
    by_cases zero : M.length = 0
    · rw [zero,Nat.mul_zero] at b
      omega
    · omega
  obtain ⟨z,blank⟩ := blank_path (by omega) le eq h
  have lt : n/2 < 2^(M.length-1+e) := by
    by_cases lim : 2^(M.length-1+e) ≤ n/2+1
    · have := (blank_budget (by omega) le eq blank lim).1
      omega
    · omega
  have := (Nat.log2_lt (by omega : n/2 ≠ 0)).mpr lt
  omega

end Rotary
