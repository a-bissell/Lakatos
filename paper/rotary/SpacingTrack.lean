import Spacing

/-! Convert successive gap lengths into a descending list of marker positions. -/
namespace Rotary

private theorem legal_start_le {m e : Nat} {ps : List Nat} (h : Legal m e ps) :
    e ≤ m := by
  induction ps generalizing e with
  | nil => simp only [Legal] at h; omega
  | cons p ps ih =>
    rw [Legal] at h
    have := ih h.2.2.2
    omega

/- The greatest marker strictly below x determines a single gap length. -/
private theorem gap_length_eq {M : List Nat} {x p q : Nat}
    (hp : Gap M x p) (hq : Gap M x q) : p = q := by
  obtain ⟨a, b, c, d⟩ := hp
  obtain ⟨u, v, w, z⟩ := hq
  have := d _ w (by omega)
  have := z _ c (by omega)
  omega

private theorem gap_below_top {M : List Nat} {x t p : Nat} (lt : x < t) :
    Gap (t :: M) x p ↔ Gap M x p := by
  constructor
  · rintro ⟨a, b, c, d⟩
    have mem : x-p ∈ M := (List.mem_cons.mp c).resolve_left (by omega)
    exact ⟨a, b, mem, fun y hy => d y (List.mem_cons.mpr (.inr hy))⟩
  · rintro ⟨a, b, c, d⟩
    refine ⟨a, b, List.mem_cons.mpr (.inr c), ?_⟩
    intro y hy ly
    rcases List.mem_cons.mp hy with eq | mem
    · omega
    exact d y mem ly

/- Record every realized gap in the input list. Thus a fresh head length
   cannot reappear among the gaps of the smaller track. -/
private theorem gaps_track_aux {m e : Nat} {ps : List Nat} (he : e ≤ m)
    (h : Spaced m e ps) :
    ∃ M : List Nat, M.Nodup ∧ M.length = ps.length + 1 ∧ Track m e M ∧
      ∀ x ∈ M, ∀ p, Gap M x p → p ∈ ps := by
  induction ps generalizing e with
  | nil =>
    have eq : e = m := h.2
    refine ⟨[0], by simp, rfl, ⟨by simp, by simp [eq], ?_, ?_, ?_⟩, ?_⟩
    · simp
    · simp
    · simp
    · intro x hx p hp
      have := List.mem_singleton.mp hx
      obtain ⟨a, b, _⟩ := hp
      omega
  | cons p ps ih =>
    obtain ⟨nd, legal⟩ := h
    obtain ⟨fresh, nd'⟩ := List.nodup_cons.mp nd
    rw [Legal] at legal
    obtain ⟨pos, short, triple, tail⟩ := legal
    have inRange := legal_start_le tail
    obtain ⟨M, distinct, len, tr, used⟩ := ih inRange ⟨nd', tail⟩
    let t := m-e
    have below : ∀ x ∈ M, x < t := by
      intro x hx
      have := tr.bound x hx
      omega
    have topGap : Gap (t :: M) t p := by
      have pred : t-p = m-(e+p) := by omega
      refine ⟨pos, by omega, List.mem_cons.mpr (.inr (pred.symm ▸ tr.top)), ?_⟩
      intro y hy lt
      rw [pred]
      exact tr.bound y ((List.mem_cons.mp hy).resolve_left (by omega))
    have classify : ∀ x ∈ t :: M, ∀ q, Gap (t :: M) x q →
        (x = t ∧ q = p) ∨ (x ∈ M ∧ Gap M x q ∧ q ∈ ps) := by
      intro x hx q g
      rcases List.mem_cons.mp hx with rfl | mem
      · exact .inl ⟨rfl, gap_length_eq g topGap⟩
      have prior := (gap_below_top (below x mem)).mp g
      exact .inr ⟨mem, prior, used x mem q prior⟩
    refine ⟨t :: M, List.nodup_cons.mpr ⟨?_, distinct⟩, by simp [len],
      ⟨List.mem_cons.mpr (.inr tr.home), List.mem_cons_self, ?_, ?_, ?_⟩, ?_⟩
    · intro mem
      exact Nat.lt_irrefl t (below t mem)
    · intro x hx
      rcases List.mem_cons.mp hx with rfl | mem
      · exact Nat.le_refl _
      exact Nat.le_of_lt (below x mem)
    · intro x hx px
      rcases List.mem_cons.mp hx with rfl | mem
      · exact ⟨p, topGap, by omega, triple⟩
      obtain ⟨q, gap, a, b⟩ := tr.gaps x mem px
      exact ⟨q, (gap_below_top (below x mem)).mpr gap, a, b⟩
    · intro x hx y hy q gx gy
      rcases classify x hx q gx with ⟨xt, qp⟩ | ⟨xm, xg, qs⟩ <;>
        rcases classify y hy q gy with ⟨yt, qp'⟩ | ⟨ym, yg, qs'⟩
      · exact xt.trans yt.symm
      · exact False.elim (fresh (qp ▸ qs'))
      · exact False.elim (fresh (qp' ▸ qs))
      · exact tr.unique x xm y ym q xg yg
    · intro x hx q g
      rcases classify x hx q g with ⟨_, eq⟩ | ⟨_, _, mem⟩
      · exact List.mem_cons.mpr (.inl eq)
      exact List.mem_cons.mpr (.inr mem)

theorem gaps_track {m e : Nat} {ps : List Nat} (he : e ≤ m) (h : Spaced m e ps) :
    ∃ M : List Nat, M.Nodup ∧ M.length = ps.length + 1 ∧ Track m e M := by
  obtain ⟨M, nd, len, track, _⟩ := gaps_track_aux he h
  exact ⟨M, nd, len, track⟩

#print axioms Rotary.gaps_track

end Rotary
