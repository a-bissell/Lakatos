import Policy

namespace Penalty

-- r is the number of gathers still to go before disclosure, t the horizon.
-- Each reveal gives a separate physical continuation for each current pair.
def Reveal (m : Nat) : Nat → Nat → Belief → Prop
  | 0, t, S => ∀ x y, S x y → Physical m t (fun u v => u=x ∧ v=y)
  | _+1, 0, S => Physical m 0 S
  | r+1, t+1, S => ∀ i j : Nat, i<3 → j<3 →
      ∃ a b, legal i j a b ∧ Reveal m r t (update m S i j a b)

def Delayed (m r t : Nat) := Reveal m r t (interval 0 (6*m))

theorem restrictPhysical {m t S T} (w : Physical m t S)
    (sub : ∀ x y, T x y → S x y) : Physical m t T := by
  obtain ⟨p,h⟩ := (Replay.replay _).mp w
  exact (Replay.replay _).mpr ⟨p,fun x y s => h x y (sub x y s)⟩

theorem ignoreReveal {m t S} (r : Nat) (w : Physical m t S) : Reveal m r t S := by
  induction r generalizing t S with
  | zero =>
    intro x y s
    apply restrictPhysical w
    rintro _ _ ⟨rfl,rfl⟩
    exact s
  | succ r ih =>
    cases t with
    | zero => exact w
    | succ t =>
      intro i j hi hj
      obtain ⟨a,b,L,H⟩ := w i j hi hj
      exact ⟨a,b,L,ih H⟩

theorem restrictReveal {m r t S T} (w : Reveal m r t S)
    (sub : ∀ x y, T x y → S x y) : Reveal m r t T := by
  induction r generalizing t S T with
  | zero => exact fun x y s => w _ _ (sub x y s)
  | succ r ih =>
    cases t with
    | zero => exact restrictPhysical w sub
    | succ t =>
      intro i j hi hj
      obtain ⟨a,b,L,H⟩ := w i j hi hj
      refine ⟨a,b,L,ih H ?_⟩
      rintro _ _ ⟨x,y,s,e,f,rfl,rfl⟩
      exact ⟨x,y,sub x y s,e,f,rfl,rfl⟩

theorem oneLater {m r t} (w : Delayed m r t) : Delayed m (r+1) (t+1) := by
  intro i j hi hj
  refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,restrictReveal w ?_⟩
  rintro _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩
  let idOrder : Replay.Action := ⟨id,fun _ _ h => h,fun a => ⟨a,rfl⟩⟩
  unfold interval at *
  have X : x < 3*(2*m) := by omega
  have Y : y < 3*(2*m) := by omega
  have dx : Replay.land (2*m) idOrder x = deal m (x%3) x := Replay.land_eq _ _ _
  have dy : Replay.land (2*m) idOrder y = deal m (y%3) y := Replay.land_eq _ _ _
  have A := Replay.inDeck X idOrder
  have B := Replay.inDeck Y idOrder
  have C := Replay.noCollision X Y idOrder
  omega

theorem later {m r t s} (h : Delayed m r t) (le : r ≤ s) :
    Delayed m s (t+(s-r)) := by
  induction le with
  | refl => simpa using h
  | @step n hn ih =>
    have z : r ≤ n := hn
    rw [show t+(n+1-r)=t+(n-r)+1 by omega]
    exact oneLater ih

-- The next pair of reports separates the remaining possibilities at disclosure.
theorem simulate {m r t S} (w : Reveal m r t S) (D : Thin S (3^(r+1))) :
    Physical m t S := by
  induction r generalizing t S with
  | zero =>
    cases t with
    | zero => exact fun x y s => w x y s x y ⟨rfl,rfl⟩
    | succ t =>
      intro i j hi hj
      by_cases E : ∃ x y, S x y ∧ x%3=i ∧ y%3=j
      · obtain ⟨x,y,s,rfl,rfl⟩ := E
        obtain ⟨a,b,L,H⟩ := w x y s (x%3) (y%3) hi hj
        refine ⟨a,b,L,restrictPhysical H ?_⟩
        rintro _ _ ⟨u,v,s',e,f,rfl,rfl⟩
        have := D x y u v s s'
        have := D u v x y s' s
        exact ⟨u,v,⟨by omega,by omega⟩,e,f,rfl,rfl⟩
      · refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,?_⟩
        have empty : ∀ u v, ¬ update m S i j i j u v := by
          rintro _ _ ⟨x,y,s,hx,hy,_⟩
          exact E ⟨x,y,s,hx,hy⟩
        apply (transfer (T := fun _ _ => False) ?_).mpr (emptyWin (by simp))
        exact ⟨fun x y s => (empty x y s).elim,fun _ _ h => h.elim⟩
  | succ r ih =>
    cases t with
    | zero => exact w
    | succ t =>
      intro i j hi hj
      obtain ⟨a,b,L,H⟩ := w i j hi hj
      refine ⟨a,b,L,ih H ?_⟩
      rintro _ _ _ _ ⟨x,y,s,e1,e2,rfl,rfl⟩ ⟨u,v,s',e3,e4,rfl,rfl⟩
      have h := D u v x y s' s
      rw [Nat.pow_succ _ (r+1)] at h
      have := Nat.pow_pos (a:=3) (n:=r+1) (by decide)
      unfold deal
      omega

theorem disclosureCurve {m k : Nat} (hk : 3 ≤ k) (eq : 3^k=2*m+1) (r : Nat) :
    Minimum (Delayed m r) (2*k+1+min r k) := by
  obtain ⟨F,R,_⟩ := physicalDepths hk eq
  constructor
  · by_cases le : r ≤ k
    · have f : Delayed m 0 (2*k+1) := by
        intro x y s
        unfold interval at s
        exact F.1 x y (by omega) (by omega) (by omega)
      rw [Nat.min_eq_left le]
      simpa using later f (Nat.zero_le r)
    · rw [show 2*k+1+min r k=3*k+1 by omega]
      exact ignoreReveal r R.1
  · intro t h
    have w := later h (Nat.le_max_left r k)
    have p := Nat.pow_le_pow_right (by decide : 0 < 3) (Nat.le_max_right r k)
    have a : physicalReports m (t+(max r k-r)) := by
      apply simulate w
      rw [Nat.pow_succ]
      unfold Thin interval
      intros
      omega
    have := R.2 _ a
    omega

#print axioms disclosureCurve
end Penalty
