import SpacingTrack
import SpacingPolicy
import SpacingBuild
import Small

/-! Turn the gap constructions and finite witnesses into feasible layouts
at the full-information deadline. The budget counts marked slots. -/

namespace Rotary

def budget (n : Nat) := (n/2).log2 + 1 + n%2

def Layout (n : Nat) (M : List Nat) :=
  M.Nodup ∧ (∀ x ∈ M, x < n) ∧ feasible n M (n/2)

def Minimum (n k : Nat) :=
  (∃ M, Layout n M ∧ M.length = k) ∧ ∀ M, Layout n M → k ≤ M.length

private theorem design_layout {n e : Nat} {ps : List Nat}
    (hm : 2 ≤ n/2) (he : e ≤ 1) (hn : n + e = 2*(n/2) + 1)
    (h : Spaced (n/2) e ps) :
    ∃ M, Layout n M ∧ M.length = ps.length + 1 := by
  obtain ⟨M, nd, count, track⟩ := gaps_track (by omega) h
  refine ⟨M, ⟨nd, ?_, track_feasible hm he hn track⟩, count⟩
  intro x hx
  have := track.bound x hx
  omega

theorem marker_upper {n : Nat} (hn : 3 ≤ n) (ok : n ∉ [3,5,7,9]) :
    ∃ M, Layout n M ∧ M.length ≤ budget n + 1 := by
  by_cases small : n/2 < 21
  · obtain ⟨M, nd, valid, count, wins⟩ := small_layout hn small ok
    exact ⟨M, ⟨nd, valid, wins⟩, by unfold budget; omega⟩
  let e := 1 - n%2
  have he : e ≤ 1 := by omega
  have bounds : 2^((n/2).log2) ≤ n/2 ∧ n/2 < 2^((n/2).log2+1) :=
    (Nat.log2_eq_iff (by omega)).mp rfl
  have gaps : ∃ ps, Spaced (n/2) e ps ∧ ps.length + e ≤ (n/2).log2 + 2 := by
    by_cases medium : n/2 < 64
    · exact medium_gaps (by omega) medium he bounds.1 bounds.2
    · exact large_gaps (by omega) he bounds.1 bounds.2
  obtain ⟨ps, spaced, count⟩ := gaps
  obtain ⟨M, layout, len⟩ := design_layout (by omega) he (by omega) spaced
  exact ⟨M, layout, by unfold budget; omega⟩

/-- Both parities attain the lower budget at diameter 3·2^d − 6. -/
theorem low_family_layout {n d : Nat} (hd : 4 ≤ d) (hs : n/2 = 3*2^d-6) :
    ∃ M, Layout n M ∧ M.length ≤ budget n := by
  let e := 1 - n%2
  have he : e ≤ 1 := by omega
  have big : 16 ≤ 2^d := Nat.pow_le_pow_right (n := 2) (by decide) hd
  have log : (n/2).log2 = d+1 := by
    apply (Nat.log2_eq_iff (by omega)).mpr
    rw [Nat.pow_succ, Nat.pow_succ, Nat.pow_succ]
    omega
  obtain ⟨ps, spaced, count⟩ := sparse_family hd he
  rw [← hs] at spaced
  obtain ⟨M, layout, len⟩ := design_layout (by omega) he (by omega) spaced
  exact ⟨M, layout, by unfold budget; omega⟩

#print axioms Rotary.marker_upper
#print axioms Rotary.low_family_layout

end Rotary
