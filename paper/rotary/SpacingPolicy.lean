import Spacing

/-!
Attaining the diameter with a spaced binary track. The probe uses the
uniform cutoff L = ⌊(m+1)/3⌋ if the first hit occurs at q < L, otherwise
it does not move. This can probe farther than the longest candidate gap
in the paper. The same time budget works since q + 2L ≤ m when q < L.
-/

namespace Rotary

/- A certificate supplies a single observation tree for the whole set of
   possible slots. The controller never learns which membership proof held. -/
private def Route (n : Nat) (M : List Nat) (t : Nat) (S : Nat → Prop) : Prop :=
  ∃ p : Policy t, ∀ x, S x → run n M.contains t p x = 0

private theorem after_move {n t : Nat} {M : List Nat} {S T : Nat → Prop}
    (d : Move) (rest : Route n M t T)
    (next : ∀ x, S x → T (step n d x)) : Route n M (t+1) S := by
  obtain ⟨p, hp⟩ := rest
  exact ⟨fun _ => (d, p), fun x hx => hp _ (next x hx)⟩

/- Both continuations start with the current reading. Reuse its bit when
   selecting the first move and subtree, without taking an extra tick. -/
private theorem read_bit {n t : Nat} {M : List Nat} {S : Nat → Prop}
    (blank : Route n M (t+1) (fun x => S x ∧ x ∉ M))
    (hit : Route n M (t+1) (fun x => S x ∧ x ∈ M)) : Route n M (t+1) S := by
  obtain ⟨b, hb⟩ := blank
  obtain ⟨a, ha⟩ := hit
  refine ⟨fun bit => if bit then a true else b false, ?_⟩
  intro x hx
  simp only [run]
  cases e : M.contains x
  · have h := hb x ⟨hx, fun h => by rw [List.contains_iff_mem.mpr h] at e; contradiction⟩
    rw [run, e] at h
    exact h
  · have h := ha x ⟨hx, List.contains_iff_mem.mp e⟩
    rw [run, e] at h
    exact h

private theorem known_route {n t x : Nat} (M : List Nat) (hx : x < n)
    (near : x ≤ t ∨ n ≤ x+t) : finish n M.contains t x := by
  induction t generalizing x with
  | zero =>
    have : x = 0 := by omega
    exact ⟨(), this⟩
  | succ t ih =>
    have choose : ∃ d, step n d x ≤ t ∨ n ≤ step n d x + t := by
      by_cases e : x = 0
      · exact ⟨.stay, .inl (by simp [step, e])⟩
      by_cases a : x ≤ t+1
      · exact ⟨.ccw, .inl (by simp [step, e]; omega)⟩
      exact ⟨.cw, by simp only [step]; split <;> omega⟩
    obtain ⟨d, hd⟩ := choose
    obtain ⟨q, hq⟩ := ih (stays_in_ring hx d) hd
    exact ⟨fun _ => (d,q), hq⟩

private theorem identified {n t : Nat} {M : List Nat} {S : Nat → Prop}
    (same : ∀ x y, S x → S y → x = y)
    (near : ∀ x, S x → x < n ∧ (x ≤ t ∨ n ≤ x+t)) : Route n M t S := by
  by_cases possible : ∃ x, S x
  · obtain ⟨x, hx⟩ := possible
    obtain ⟨p, hp⟩ := known_route M (near x hx).1 (near x hx).2
    refine ⟨p, ?_⟩
    intro y hy
    rw [same y x hy hx]
    exact hp
  exact ⟨sweep t, fun x hx => (possible ⟨x, hx⟩).elim⟩

/- q clockwise moves brought the first hit. j ≥ 1 probe moves have since
   been made counterclockwise. Either the hit was at zero or it was at a
   mark a with a predecessor gap p still consistent with the readings. -/
private def Probing (n m q j : Nat) (M : List Nat) (x : Nat) : Prop :=
  x = n-j ∨ ∃ a ∈ M, ∃ p, Gap M a p ∧ a+p ≤ m+1 ∧ 3*p ≤ m+1 ∧
    q < p ∧ j ≤ p ∧ x = a-j

private theorem second_hit {n m e q j x : Nat} {M : List Nat}
    (_hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m+1) (h : Track m e M)
    (hj : 0 < j) (cap : 3*j ≤ m+1) (state : Probing n m q j M x) (hit : x ∈ M) :
    ∃ a ∈ M, Gap M a j ∧ x = a-j ∧ a+q ≤ m := by
  rcases state with rfl | ⟨a, ha, p, gap, room, _, hq, hp, rfl⟩
  · have := h.bound _ hit
    omega
  have hx := gap.2.2.2 _ hit (by have := gap.2.1; omega)
  have eq : p = j := by have := gap.2.1; omega
  subst p
  exact ⟨a, ha, gap, rfl, by omega⟩

private theorem probe_route {n m e q j t : Nat} {M : List Nat}
    (hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m+1) (h : Track m e M)
    (hj : 0 < j) (cap : j ≤ (m+1)/3) (budget : q + 2*((m+1)/3) ≤ m)
    (time : q+j+t = m) : Route n M t (Probing n m q j M) := by
  induction t generalizing j with
  | zero => omega
  | succ t ih =>
    have detect (x : Nat) := second_hit (q := q) (j := j) (x := x) hm he hn h hj (by omega)
    apply read_bit
    · by_cases stop : j = (m+1)/3
      · have back : ∀ x, Probing n m q j M x ∧ x ∉ M → x = n-j := by
          rintro x ⟨state, blank⟩
          rcases state with home | ⟨a, _, p, gap, _, hp, _, long, rfl⟩
          · exact home
          have eq : j = p := by omega
          rw [eq] at blank
          exact (blank gap.2.2.1).elim
        apply identified
        · exact fun x y hx hy => (back x hx).trans (back y hy).symm
        · intro x hx
          have := back x hx
          omega
      apply after_move .ccw (ih (j := j+1) (by omega) (by omega) (by omega))
      rintro x ⟨state, blank⟩
      rcases state with rfl | ⟨a, ha, p, gap, room, hp, hq, long, rfl⟩
      · left
        simp only [step]
        split <;> omega
      have strict : j < p := by
        by_cases eq : j = p
        · subst j
          exact (blank gap.2.2.1).elim
        omega
      refine .inr ⟨a, ha, p, gap, room, hp, hq, strict, ?_⟩
      have := gap.2.1
      simp only [step]
      split <;> omega
    · apply identified
      · rintro x y ⟨sx, mx⟩ ⟨sy, my⟩
        obtain ⟨a, ha, ga, ex, _⟩ := detect x sx mx
        obtain ⟨b, hb, gb, ey, _⟩ := detect y sy my
        rw [ex, ey, h.unique a ha b hb j ga gb]
      · rintro x ⟨sx, mx⟩
        obtain ⟨a, _, _, ex, room⟩ := detect x sx mx
        omega

/- During the initial clockwise sweep, the last q slots were blank. A
   wraparound would hit the mark at zero, so the interval is unwrapped
   unless the current position is itself zero. -/
private def Seeking (n q : Nat) (M : List Nat) (x : Nat) : Prop :=
  x < n ∧ (x = 0 ∨ (q ≤ x ∧ ∀ y ∈ M, y < x → y+q < x))

private theorem continue_sweep {n q x : Nat} {M : List Nat} (home : 0 ∈ M)
    (state : Seeking n q M x) (blank : x ∉ M) :
    Seeking n (q+1) M (step n .cw x) := by
  refine ⟨stays_in_ring state.1 _, ?_⟩
  rcases state.2 with rfl | ⟨bound, clear⟩
  · exact (blank home).elim
  simp only [step]
  split
  · exact .inl rfl
  refine .inr ⟨by omega, ?_⟩
  intro y hy lt
  have neq : y ≠ x := by rintro rfl; contradiction
  have := clear y hy (by omega)
  omega

private theorem first_hit {n m e q x : Nat} {M : List Nat} (h : Track m e M)
    (state : Seeking n q M x) (hit : x ∈ M) :
    x = 0 ∨ ∃ p, Gap M x p ∧ x+p ≤ m+1 ∧ 3*p ≤ m+1 ∧ q < p := by
  by_cases z : x = 0
  · exact .inl z
  obtain ⟨p, gap, room, short⟩ := h.gaps x hit (by omega)
  have := (state.2.resolve_left z).2 _ gap.2.2.1 (by
    have := gap.1
    omega)
  exact .inr ⟨p, gap, room, short, by omega⟩

private theorem sweep_route {n m e q t : Nat} {M : List Nat}
    (hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m+1) (h : Track m e M)
    (time : q+t = m) : Route n M t (Seeking n q M) := by
  induction t generalizing q with
  | zero =>
    refine ⟨(), ?_⟩
    intro x hx
    change x = 0
    rcases hx with ⟨lt, z | ⟨_, clear⟩⟩
    · exact z
    by_cases a : x ≤ m
    · by_cases z : x = 0
      · exact z
      have := clear 0 h.home (by omega)
      omega
    have := clear (m-e) h.top (by omega)
    omega
  | succ t ih =>
    apply read_bit
    · exact after_move .cw (ih (q := q+1) (by omega))
        (fun _ hx => continue_sweep h.home hx.1 hx.2)
    by_cases early : q < (m+1)/3
    · have rest := probe_route (q := q) (j := 1) (t := t) hm he hn h
        (by omega) (by omega) (by omega) (by omega)
      apply after_move .ccw rest
      rintro x ⟨state, hit⟩
      rcases first_hit h state hit with rfl | ⟨p, gap, room, short, hq⟩
      · left
        simp [step]
      refine .inr ⟨x, hit, p, gap, room, short, hq, gap.1, ?_⟩
      have := gap.1
      have := gap.2.1
      simp [step, show x ≠ 0 by omega]
    have at_home : ∀ x, Seeking n q M x ∧ x ∈ M → x = 0 := by
      rintro x ⟨state, hit⟩
      rcases first_hit h state hit with z | ⟨p, _, _, short, hq⟩
      · exact z
      omega
    apply identified
    · exact fun x y hx hy => (at_home x hx).trans (at_home y hy).symm
    · intro x hx
      have := at_home x hx
      omega

theorem track_feasible {n m e : Nat} {M : List Nat}
    (hm : 2 ≤ m) (he : e ≤ 1) (hn : n + e = 2*m+1) (h : Track m e M) :
    feasible n M m := by
  obtain ⟨p, hp⟩ := sweep_route (q := 0) (t := m) hm he hn h (by omega)
  refine ⟨p, ?_⟩
  intro x hx
  exact hp x ⟨List.mem_range.mp hx, .inr ⟨Nat.zero_le _, fun _ _ lt => lt⟩⟩

#print axioms Rotary.track_feasible

end Rotary
