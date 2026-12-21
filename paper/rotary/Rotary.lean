import Std

/-!
One binary measurement is made before each unit command. A policy is a tree
indexed by its remaining depth. Separate subtrees remember the whole history,
and neither branch can inspect the position directly.

The recursion over lists is proved equivalent to the policy semantics for
any ring. The home-mark delay law holds for all sizes. Finite classifications
for eight slots and for the four small odd rings use kernel reduction.

Check from the repository root with Lean 4.37.1 and its standard library:
  lean -DwarningAsError=true paper/rotary/Rotary.lean
-/

namespace Rotary

inductive Move where
  | cw | ccw | stay

def step (n : Nat) : Move → Nat → Nat
  | .cw, x => if x + 1 = n then 0 else x + 1
  | .ccw, x => if x = 0 then n - 1 else x - 1
  | .stay, x => x

theorem stays_in_ring {n x : Nat} (hx : x < n) (d : Move) : step n d x < n := by
  cases d <;> simp only [step] <;> (try split) <;> omega

theorem injective_on_ring {n x y : Nat} (hx : x < n) (hy : y < n) (d : Move)
    (h : step n d x = step n d y) : x = y := by
  cases d <;> simp only [step] at h <;> (try split at h) <;> (try split at h) <;> omega

def Policy : Nat → Type
  | 0 => Unit
  | t+1 => Bool → Move × Policy t

def run (n : Nat) (mark : Nat → Bool) : (t : Nat) → Policy t → Nat → Nat
  | 0, _, x => x
  | t+1, p, x =>
    let b := p (mark x)
    run n mark t b.2 (step n b.1 x)

def homes (n : Nat) (mark : Nat → Bool) (t : Nat) (S : List Nat) :=
  ∃ p : Policy t, ∀ x ∈ S, run n mark t p x = 0

def feasible (n : Nat) (M : List Nat) (t : Nat) :=
  homes n M.contains t (List.range n)

theorem distance_bound {n t x : Nat} {mark : Nat → Bool} {p : Policy t}
    (h : run n mark t p x = 0) : x ≤ t ∨ n ≤ x + t := by
  induction t generalizing x with
  | zero => simp only [run] at h; omega
  | succ t ih =>
    rw [run] at h
    have a := ih h
    cases e : (p (mark x)).1 <;> rw [e] at a <;>
      simp only [step] at a <;> (try split at a) <;> omega

theorem diameter_lower {n t : Nat} {M : List Nat} (hn : 0 < n)
    (h : feasible n M t) : n / 2 ≤ t := by
  obtain ⟨p, w⟩ := h
  have := distance_bound (w (n / 2) (List.mem_range.mpr (by omega)))
  omega

/- Along an all-blank history each tick eliminates at most M.length starts.
   The common motion preserves distinctness of the remaining positions. -/
private theorem blank_bound {n t : Nat} {S M : List Nat} (hs : S.Nodup)
    (within : ∀ x ∈ S, x < n) (w : homes n M.contains t S) :
    S.length ≤ t * M.length + 1 := by
  induction t generalizing S with
  | zero =>
    obtain ⟨p, hp⟩ := w
    have sub : S ⊆ [0] := by
      intro x hx
      exact List.mem_singleton.mpr (hp x hx)
    simpa using hs.length_le_of_subset sub
  | succ t ih =>
    obtain ⟨p, hp⟩ := w
    let A := S.filter M.contains
    let B := S.filter fun x => !M.contains x
    let d := (p false).1
    have total : A.length + B.length = S.length := by
      rw [← List.length_append]
      exact (List.filter_append_perm M.contains S).length_eq
    have marked : A.length ≤ M.length := by
      have nd : A.Nodup := hs.sublist List.filter_sublist
      apply nd.length_le_of_subset
      intro x hx
      exact List.contains_iff_mem.mp (List.mem_filter.mp hx).2
    have valid : ∀ x ∈ B, x < n := fun x hx => within x (List.mem_filter.mp hx).1
    have nd : B.Nodup := hs.sublist List.filter_sublist
    have inj : (B.map (step n d)).Nodup := by
      apply List.pairwise_map.mpr
      exact List.Pairwise.imp_of_mem
        (fun hx hy ne e => ne (injective_on_ring (valid _ hx) (valid _ hy) d e)) nd
    have land : ∀ x ∈ B.map (step n d), x < n := by
      intro y hy
      obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
      exact stays_in_ring (valid x hx) d
    have rest : homes n M.contains t (B.map (step n d)) := by
      refine ⟨(p false).2, ?_⟩
      intro y hy
      obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
      obtain ⟨h₁, h₂⟩ := List.mem_filter.mp hx
      have e : M.contains x = false := by simpa using h₂
      have v := hp x h₁
      rw [run, e] at v
      exact v
    have next := ih inj land rest
    rw [List.length_map] at next
    rw [Nat.succ_mul]
    omega

theorem mark_lower {n t : Nat} {M : List Nat} (h : feasible n M t) :
    n ≤ t * M.length + 1 := by
  simpa using blank_bound List.nodup_range (fun _ hx => List.mem_range.mp hx) h

def sweep : (t : Nat) → Policy t
  | 0 => ()
  | t+1 => fun b => (if b then .stay else .ccw, sweep t)

private theorem sweep_ok {n t x : Nat} (hx : x ≤ t) :
    run n [0].contains t (sweep t) x = 0 := by
  induction t generalizing x with
  | zero => simp only [run]; omega
  | succ t ih =>
    rw [run]
    cases x with
    | zero => exact ih (x := 0) (by omega)
    | succ x =>
      simp [sweep, step]
      exact ih (x := x) (by omega)

theorem home_mark (n : Nat) :
    feasible n [0] (n-1) ∧ ∀ t, feasible n [0] t → n-1 ≤ t := by
  constructor
  · refine ⟨sweep (n-1), ?_⟩
    intro x hx
    have := List.mem_range.mp hx
    exact sweep_ok (by omega)
  · intro t h
    have := mark_lower h
    simp at this
    omega

/- Delayed disclosure. A common hidden policy acts for min(r,t) ticks.
   Thereafter a continuation may depend on the disclosed current position.
   Even if two paths coalesce, a successful suffix for that position can be
   used on both. If r ≥ t the continuation has zero length. -/
def finish (n : Nat) (mark : Nat → Bool) (t x : Nat) :=
  ∃ p : Policy t, run n mark t p x = 0

def delayed (n : Nat) (M : List Nat) (r t : Nat) :=
  ∃ p : Policy (min r t), ∀ x < n,
    finish n M.contains (t - min r t) (run n M.contains (min r t) p x)

private theorem can_finish {n t x : Nat} (mark : Nat → Bool) (hx : x < n)
    (h : x ≤ t ∨ n ≤ x + t) : finish n mark t x := by
  induction t generalizing x with
  | zero =>
    have : x = 0 := by omega
    exact ⟨(), this⟩
  | succ t ih =>
    have choose : ∃ d, step n d x ≤ t ∨ n ≤ step n d x + t := by
      by_cases e : x = 0
      · exact ⟨.stay, .inl (by simp [e, step])⟩
      by_cases a : x ≤ t+1
      · exact ⟨.ccw, .inl (by simp [step, e]; omega)⟩
      exact ⟨.cw, by simp only [step]; split <;> omega⟩
    obtain ⟨d, hd⟩ := choose
    obtain ⟨q, hq⟩ := ih (stays_in_ring hx d) hd
    exact ⟨fun _ => (d,q), hq⟩

private theorem suffix_bound {n x u k : Nat} {mark : Nat → Bool} (p : Policy u)
    (h : finish n mark k (run n mark u p x)) : x ≤ u+k ∨ n ≤ x+(u+k) := by
  induction u generalizing x with
  | zero =>
    obtain ⟨q, hq⟩ := h
    rw [Nat.zero_add]
    exact distance_bound (p := q) (x := x) hq
  | succ u ih =>
    rw [run] at h
    have a := ih _ h
    cases e : (p (mark x)).1 <;> rw [e] at a <;>
      simp only [step] at a <;> (try split at a) <;> omega

/- After v blank reports, every y strictly inside the interval (v,n-v)
   is consistent with the same residual policy. Inverting a single command
   expands the interval by one slot at each end, always avoiding slot zero. -/
private theorem interior {n u v : Nat} (hv : v ≤ u) (p : Policy u) :
    ∃ q : Policy (u-v), ∀ y, v < y → y+v < n → ∃ x, x ≤ y+v ∧ y ≤ x+v ∧
      run n [0].contains u p x = run n [0].contains (u-v) q y := by
  induction v generalizing u with
  | zero => exact ⟨p, fun y _ _ => ⟨y, by omega, by omega, rfl⟩⟩
  | succ v ih =>
    cases u with
    | zero => omega
    | succ u =>
      obtain ⟨q, hq⟩ := ih (u := u) (by omega) (p false).2
      rw [Nat.succ_sub_succ_eq_sub]
      refine ⟨q, ?_⟩
      intro y hy hn
      obtain ⟨x, hx, hx', a⟩ := hq y (by omega) (by omega)
      have prev : ∃ z, 0 < z ∧ z ≤ x+1 ∧ x ≤ z+1 ∧ step n (p false).1 z = x := by
        cases (p false).1
        · exact ⟨x-1, by omega, by omega, by omega, by simp only [step]; split <;> omega⟩
        · exact ⟨x+1, by omega, by omega, by omega, by simp [step]⟩
        · exact ⟨x, by omega, by omega, by omega, rfl⟩
      obtain ⟨z, hz, hz', hz'', e⟩ := prev
      refine ⟨z, by omega, by omega, ?_⟩
      have blank : [0].contains z = false := by simp [show z ≠ 0 by omega]
      rw [run, blank]
      simpa only [e] using a

/- On odd rings the two central slots share the blank reading. At least one
   must still be at maximum distance after their common next move. -/
private theorem odd_middle {n u k : Nat} (odd : n % 2 = 1) (hn : 3 ≤ n)
    (p : Policy (u+1)) (h : ∀ x, n/2 ≤ x → x ≤ n/2+1 →
      finish n [0].contains k (run n [0].contains (u+1) p x)) : n/2 ≤ u+k := by
  have residual : ∀ x, n/2 ≤ x → x ≤ n/2+1 →
      step n (p false).1 x ≤ u+k ∨ n ≤ step n (p false).1 x + (u+k) := by
    intro x hx hx'
    have a := h x hx hx'
    have blank : [0].contains x = false := by simp [show x ≠ 0 by omega]
    rw [run, blank] at a
    exact suffix_bound (p false).2 a
  have a := residual (n/2) (by omega) (by omega)
  have b := residual (n/2+1) (by omega) (by omega)
  cases e : (p false).1 <;> rw [e] at a b <;> simp only [step] at a b <;>
    (try split at a) <;> (try split at b) <;> omega

theorem delay_lower {n r t : Nat} (h : delayed n [0] r t) :
    min (n-1) (n/2+r) ≤ t := by
  by_cases tiny : n < 2
  · omega
  obtain ⟨p, hp⟩ := h
  let v := min (n/2-1) (min r t)
  obtain ⟨q, hq⟩ := interior (n := n) (v := v) (by omega) p
  have residual : ∀ y, v < y → y+v < n →
      finish n [0].contains (t - min r t) (run n [0].contains (min r t-v) q y) := by
    intro y hy hy'
    obtain ⟨x, hx, _, e⟩ := hq y hy hy'
    rw [← e]
    exact hp x (by omega)
  have lower := suffix_bound q (residual (n/2) (by omega) (by omega))
  by_cases odd : n % 2 = 1
  · generalize e : min r t - v = w at q residual
    cases w with
    | zero => omega
    | succ u =>
      have := odd_middle (u := u) (k := t - min r t) odd (by omega) q
        (fun x h₁ h₂ => residual x (by omega) (by omega))
      omega
  omega

private theorem sweep_pos (n t x : Nat) :
    run n [0].contains t (sweep t) x = x-t := by
  induction t generalizing x with
  | zero => rfl
  | succ t ih =>
    rw [run]
    cases x <;> simp [sweep, step, ih]

theorem home_delay (n r : Nat) :
    delayed n [0] r (min (n-1) (n/2+r)) ∧
    ∀ t, delayed n [0] r t → min (n-1) (n/2+r) ≤ t := by
  refine ⟨?_, fun _ h => delay_lower h⟩
  refine ⟨sweep _, ?_⟩
  intro x hx
  rw [sweep_pos]
  apply can_finish _ (by omega)
  omega

def branch (n : Nat) (mark : Nat → Bool) (S : List Nat) (b : Bool) (d : Move) :=
  (S.filter fun x => mark x == b).map (step n d)

def moves : List Move := [.cw, .ccw, .stay]

def win (n : Nat) (mark : Nat → Bool) : Nat → List Nat → Bool
  | 0, S => S.all (· == 0)
  | t+1, S =>
    (S.all fun x => decide (x ≤ t+1 ∨ n ≤ x + (t+1))) &&
    [false, true].all fun b => moves.any fun d =>
      win n mark t (branch n mark S b d)

theorem win_iff (n : Nat) (mark : Nat → Bool) (t : Nat) (S : List Nat) :
    win n mark t S = true ↔ homes n mark t S := by
  induction t generalizing S with
  | zero =>
    simp only [win, List.all_eq_true, beq_iff_eq]
    exact ⟨fun h => ⟨(), h⟩, fun ⟨_, h⟩ => h⟩
  | succ t ih =>
    rw [win, Bool.and_eq_true, List.all_eq_true, List.all_eq_true]
    constructor
    · rintro ⟨_, h⟩
      have choose : ∀ b : Bool, ∃ z : Move × Policy t,
          ∀ x ∈ S, mark x = b → run n mark t z.2 (step n z.1 x) = 0 := by
        intro b
        obtain ⟨d, _, hw⟩ := List.any_eq_true.mp (h b (by cases b <;> simp))
        obtain ⟨p, hp⟩ := (ih _).mp hw
        refine ⟨(d, p), ?_⟩
        intro x hx hb
        exact hp _ (List.mem_map.mpr ⟨x, List.mem_filter.mpr ⟨hx, beq_iff_eq.mpr hb⟩, rfl⟩)
      obtain ⟨u, hu⟩ := choose false
      obtain ⟨v, hv⟩ := choose true
      refine ⟨fun b => if b then v else u, ?_⟩
      intro x hx
      simp only [run]
      cases e : mark x
      · exact hu x hx e
      · exact hv x hx e
    · rintro ⟨p, hp⟩
      constructor
      · intro x hx
        exact decide_eq_true (distance_bound (hp x hx))
      intro b _
      refine List.any_eq_true.mpr ⟨(p b).1, ?_, (ih _).mpr ⟨(p b).2, ?_⟩⟩
      · cases (p b).1 <;> simp [moves]
      intro y hy
      obtain ⟨x, h, rfl⟩ := List.mem_map.mp hy
      obtain ⟨hx, hb⟩ := List.mem_filter.mp h
      have v := hp x hx
      rw [run, beq_iff_eq.mp hb] at v
      exact v

/- Repeated entries allow one and two marks in the same finite check. -/
def exceptional (a b c : Nat) : Bool :=
  (a == 1 && b == 3 && c == 4) || (a == 4 && b == 5 && c == 7)

private def checkThree :=
  (List.range 8).all fun a =>
    (List.range 8).all fun b =>
      (List.range 8).all fun c =>
        if a ≤ b ∧ b ≤ c then
          win 8 [a,b,c].contains 4 (List.range 8) == exceptional a b c
        else true

set_option maxHeartbeats 5000000 in
private theorem checked : checkThree = true := by decide +kernel

theorem three_marks {a b c : Nat} (hab : a ≤ b) (hbc : b ≤ c) (hc : c < 8) :
    feasible 8 [a,b,c] 4 ↔
    (a = 1 ∧ b = 3 ∧ c = 4) ∨ (a = 4 ∧ b = 5 ∧ c = 7) := by
  have h := checked
  unfold checkThree at h
  simp only [List.all_eq_true, List.mem_range] at h
  have v := h a (by omega) b (by omega) c hc
  rw [ite_eq_left ⟨hab, hbc⟩, beq_iff_eq] at v
  unfold feasible
  rw [← win_iff, v]
  simp [exceptional, and_assoc]

theorem optimal_eight :
    feasible 8 [1,3,4] 4 ∧ feasible 8 [4,5,7] 4 ∧
    ∀ M t, feasible 8 M t → 4 ≤ t := by
  exact ⟨(three_marks (by decide) (by decide) (by decide)).mpr (.inl ⟨rfl,rfl,rfl⟩),
         (three_marks (by decide) (by decide) (by decide)).mpr (.inr ⟨rfl,rfl,rfl⟩),
         fun _ _ h => diameter_lower (by decide) h⟩

/- Enumerate subsets of [0,n). Only the sensor values on these slots matter,
   so the final exclusions also apply to arbitrary binary functions. -/
private def layouts : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => layouts n ++ (layouts n).map (n :: ·)

private theorem layout_complete (n : Nat) (mark : Nat → Bool) :
    ∃ M ∈ layouts n, ∀ x < n, M.contains x = mark x := by
  induction n with
  | zero => exact ⟨[], by simp [layouts], by omega⟩
  | succ n ih =>
    obtain ⟨M, hm, hv⟩ := ih
    have valid : ∀ y ∈ M, y < n := by
      suffices h : ∀ k, ∀ A ∈ layouts k, ∀ y ∈ A, y < k from h n M hm
      intro k
      induction k with
      | zero => simp [layouts]
      | succ k ih' =>
        intro A hA y hy
        rw [layouts, List.mem_append] at hA
        rcases hA with hA | hA
        · exact Nat.lt_succ_of_lt (ih' A hA y hy)
        obtain ⟨B, hB, rfl⟩ := List.mem_map.mp hA
        rcases List.mem_cons.mp hy with rfl | hy
        · omega
        exact Nat.lt_succ_of_lt (ih' B hB y hy)
    rw [layouts]
    cases e : mark n
    · refine ⟨M, List.mem_append.mpr (.inl hm), ?_⟩
      intro x hx
      by_cases he : x = n
      · subst x
        have hn : n ∉ M := fun h => Nat.lt_irrefl _ (valid n h)
        simp [e, hn]
      exact hv _ (by omega)
    · refine ⟨n :: M, List.mem_append.mpr (.inr (List.mem_map.mpr ⟨M, hm, rfl⟩)), ?_⟩
      intro x hx
      by_cases he : x = n
      · simp [he, e]
      simpa [he] using hv x (by omega)

private theorem run_congr {n : Nat} {mark mark' : Nat → Bool}
    (same : ∀ x < n, mark x = mark' x) {t : Nat} (p : Policy t)
    (x : Nat) (hx : x < n) : run n mark t p x = run n mark' t p x := by
  induction t generalizing x with
  | zero => rfl
  | succ t ih =>
    rw [run, run, same x hx]
    exact ih _ _ (stays_in_ring hx _)

private def excluded (n : Nat) :=
  (layouts n).all fun M => !win n M.contains (n/2) (List.range n)

set_option maxHeartbeats 12000000 in
private theorem oddChecked : [3,5,7,9].all excluded = true := by decide +kernel

theorem odd_exclusions {n : Nat} (hn : n ∈ [3,5,7,9]) (mark : Nat → Bool)
    {t : Nat} (h : homes n mark t (List.range n)) : n/2 < t := by
  have hpos : 0 < n := by simp at hn; omega
  obtain ⟨M, hm, hv⟩ := layout_complete n mark
  have f : feasible n M t := by
    obtain ⟨p, hp⟩ := h
    refine ⟨p, ?_⟩
    intro x hx
    rw [run_congr hv p x (List.mem_range.mp hx)]
    exact hp x hx
  have l := diameter_lower hpos f
  have bad := List.all_eq_true.mp (List.all_eq_true.mp oddChecked n hn) M hm
  by_cases e : t = n/2
  · subst t
    have yes := (win_iff _ _ _ _).mpr f
    simp [yes] at bad
  omega

theorem odd_witnesses :
    feasible 3 [0] 2 ∧ feasible 5 [0,1] 3 ∧
    feasible 7 [1,3] 4 ∧ feasible 9 [0,1,3] 5 := by
  simp only [feasible, ← win_iff]
  decide +kernel

/- Without a third marked position, four ticks are impossible on eight slots.
   This check permits any order of the two entries, including repetitions. -/
private theorem smallChecked :
    (List.range 8).all (fun a =>
      (List.range 8).all fun b => !win 8 [a,b].contains 4 (List.range 8)) = true := by
  decide +kernel

theorem min_three {M : List Nat} (bound : ∀ x ∈ M, x < 8) (h : feasible 8 M 4) :
    3 ≤ M.length := by
  have l := mark_lower h
  match M with
  | [] => simp at l
  | [_] => simp at l
  | [a,b] =>
    have bad := List.all_eq_true.mp
      (List.all_eq_true.mp smallChecked a (List.mem_range.mpr (bound a (by simp))))
      b (List.mem_range.mpr (bound b (by simp)))
    have yes := (win_iff _ _ _ _).mpr h
    simp [yes] at bad
  | _ :: _ :: _ :: _ => simp

set_option maxHeartbeats 5000000 in
private theorem spacedChecked :
    (List.range 8).all (fun t => !win 8 [0,3,6].contains t (List.range 8)) = true ∧
    win 8 [0,3,6].contains 8 (List.range 8) = true := by decide +kernel

theorem spaced_eight :
    feasible 8 [0,3,6] 8 ∧ ∀ t, feasible 8 [0,3,6] t → 8 ≤ t := by
  refine ⟨(win_iff _ _ _ _).mp spacedChecked.2, ?_⟩
  intro t h
  apply Nat.le_of_not_gt
  intro lt
  have bad := List.all_eq_true.mp spacedChecked.1 t (List.mem_range.mpr lt)
  have yes := (win_iff _ _ _ _).mpr h
  simp [yes] at bad

/- A direct controller, independent of the search. The four Boolean arguments
   are the successive readings on a single root-to-leaf path. -/
def fourTicks : Policy 4 :=
  fun a => (if a then .ccw else .cw, fun b =>
    (if a || b then .ccw else .cw, fun c =>
      (if b || c then .ccw else .cw, fun d =>
        (if d then .ccw else if !a && b && !c then .cw else .stay, ()))))

theorem four_ticks_replay (x : Nat) (hx : x < 8) :
    run 8 [1,3,4].contains 4 fourTicks x = 0 := by
  have all : (List.range 8).all (fun i => run 8 [1,3,4].contains 4 fourTicks i == 0) =
      true := by decide +kernel
  exact beq_iff_eq.mp (List.all_eq_true.mp all x (List.mem_range.mpr hx))

#print axioms Rotary.win_iff
#print axioms Rotary.diameter_lower
#print axioms Rotary.mark_lower
#print axioms Rotary.home_mark
#print axioms Rotary.home_delay
#print axioms Rotary.three_marks
#print axioms Rotary.optimal_eight
#print axioms Rotary.odd_exclusions
#print axioms Rotary.odd_witnesses
#print axioms Rotary.min_three
#print axioms Rotary.spaced_eight
#print axioms Rotary.four_ticks_replay

end Rotary
