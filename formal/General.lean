import Penalty

namespace Penalty
-- Arbitrary equal piles, arbitrary prescribed positions.
structure Game where
  b : Nat
  q : Nat
  A : Nat
  B : Nat
  many : 2 ≤ b
  size : 0 < q

namespace Game
variable (g : Game)

def orders := {p : Nat → Nat //
    (∀ i, i < g.b → p i < g.b) ∧
    (∀ i j, i < g.b → j < g.b → p i = p j → i = j) ∧
    ∀ a, a < g.b → ∃ i, i < g.b ∧ p i = a}

def fixed : g.orders :=
  ⟨id,fun _ h => h,fun _ _ _ _ e => e,fun a h => ⟨a,h,rfl⟩⟩

def move (p : g.orders) (x : Nat) :=
  g.q*p.val (x%g.b) + (g.q-1-x/g.b)

def child (S : Belief) (i j : Nat) (p : g.orders) : Belief :=
  fun u v => ∃ x y, S x y ∧ x%g.b=i ∧ y%g.b=j ∧ g.move p x=u ∧ g.move p y=v

def known : Nat → Nat → Nat → Prop
  | 0, x, y => x=g.A ∧ y=g.B
  | t+1, x, y => ∃ p : g.orders, known t (g.move p x) (g.move p y)

def win : Nat → Nat → Belief → Prop
  | 0, t, S => ∀ x y, S x y → g.known t x y
  | _+1, 0, S => ∀ x y, S x y → x=g.A ∧ y=g.B
  | r+1, t+1, S => ∀ i j : Nat, i<g.b → j<g.b →
      ∃ p : g.orders, win r t (g.child S i j p)

def starts := interval 0 (g.b*g.q)
def D (r t : Nat) := g.win r t g.starts
def reports (t : Nat) := g.D t t

theorem shrink {x y d : Nat} (e : x%g.b=y%g.b) (h : x < y+d*g.b) :
    x/g.b < y/g.b+d := by
  apply Nat.lt_of_mul_lt_mul_left (a:=g.b)
  have := Nat.div_add_mod x g.b
  have := Nat.div_add_mod y g.b
  rw [Nat.mul_add,Nat.mul_comm g.b d]
  omega

theorem simulate {r t S} (w : g.win r t S) (thin : Thin S (g.b^(r+1))) :
    g.win t t S := by
  have pos : 0 < g.b := by have := g.many; omega
  induction r generalizing t S with
  | zero =>
    cases t with
    | zero => exact w
    | succ t =>
      intro i j hi hj
      have singleton : ∀ {u v} {T : Belief}, g.known t u v →
          (∀ x y, T x y → x=u ∧ y=v) → g.win t t T := by
        clear w
        induction t with
        | zero => rintro u v T ⟨rfl,rfl⟩ sub; exact sub
        | succ t ih =>
          rintro u v T ⟨p,H⟩ sub i j _ _
          refine ⟨p,ih H ?_⟩
          rintro _ _ ⟨x,y,s,_,_,rfl,rfl⟩
          obtain ⟨rfl,rfl⟩ := sub x y s
          exact ⟨rfl,rfl⟩
      by_cases E : ∃ x y, S x y ∧ x%g.b=i ∧ y%g.b=j
      · obtain ⟨x,y,s,rfl,rfl⟩ := E
        obtain ⟨p,H⟩ := w x y s
        refine ⟨p,singleton H ?_⟩
        rintro _ _ ⟨u,v,s',a,b,rfl,rfl⟩
        have d := thin x y u v s s'
        have f := thin u v x y s' s
        simp at d f
        have xu := g.shrink (d:=1) a.symm (by omega)
        have ux := g.shrink (d:=1) a (by omega)
        have yv := g.shrink (d:=1) b.symm (by omega)
        have vy := g.shrink (d:=1) b (by omega)
        unfold move
        rw [a,b,show u/g.b=x/g.b by omega,show v/g.b=y/g.b by omega]
        exact ⟨rfl,rfl⟩
      · have empty : ∀ (n : Nat) (T : Belief), (∀ x y, ¬ T x y) → g.win n n T := by
          intro n
          induction n with
          | zero => exact fun _ e x y h => (e x y h).elim
          | succ n ih =>
            intro T e i j _ _
            refine ⟨g.fixed,ih _ ?_⟩
            rintro _ _ ⟨x,y,s,_⟩
            exact e x y s
        refine ⟨g.fixed,empty _ _ ?_⟩
        rintro _ _ ⟨x,y,s,a,b,_⟩
        exact E ⟨x,y,s,a,b⟩
  | succ r ih =>
    cases t with
    | zero => exact w
    | succ t =>
      intro i j hi hj
      obtain ⟨p,H⟩ := w i j hi hj
      refine ⟨p,ih H ?_⟩
      rintro _ _ _ _ ⟨x,y,s,a,b,rfl,rfl⟩ ⟨u,v,s',c,d,rfl,rfl⟩
      have z := thin u v x y s' s
      rw [Nat.pow_succ _ (r+1)] at z
      have A := g.shrink (c.trans a.symm) z.1
      have B := g.shrink (d.trans b.symm) z.2
      have := Nat.pow_pos (n:=r+1) pos
      unfold move
      rw [a,b,c,d]
      omega

theorem inDeck (x : Nat) : g.move g.fixed x < g.b*g.q := by
  have pos : 0 < g.b := by have := g.many; omega
  have h := Nat.mul_le_mul_left g.q (Nat.mod_lt x pos)
  rw [Nat.mul_succ,Nat.mul_comm g.q g.b] at h
  have nonneg : 0 ≤ ((x/g.b:Nat):Int) := Int.natCast_nonneg _
  simp only [move,fixed,id]
  have := g.size
  omega

theorem distinct {x y} (hx : x < g.b*g.q) (hy : y < g.b*g.q)
    (e : g.move g.fixed x = g.move g.fixed y) : x = y := by
  have pos : 0 < g.b := by have := g.many; omega
  have nx : 0 ≤ ((x/g.b:Nat):Int) := Int.natCast_nonneg _
  have ny : 0 ≤ ((y/g.b:Nat):Int) := Int.natCast_nonneg _
  have d := g.size
  simp only [move,fixed,id] at e
  have same : x%g.b=y%g.b := by
    rcases Nat.lt_trichotomy (x%g.b) (y%g.b) with h|h|h
    · have H := Nat.mul_le_mul_left g.q h
      rw [Nat.mul_succ] at H
      omega
    · exact h
    · have H := Nat.mul_le_mul_left g.q h
      rw [Nat.mul_succ] at H
      omega
  rw [same] at e
  have X := Nat.div_lt_of_lt_mul hx
  have Y := Nat.div_lt_of_lt_mul hy
  have r := Nat.div_add_mod x g.b
  rw [same,show x/g.b=y/g.b by omega] at r
  exact r.symm.trans (Nat.div_add_mod y g.b)

theorem earlier {r t S} (w : g.win (r+1) t S) : g.win r t S := by
  have pos : 0 < g.b := by have := g.many; omega
  induction r generalizing t S with
  | zero =>
    cases t with
    | zero => exact w
    | succ t =>
      intro x y s
      obtain ⟨p,H⟩ := w _ _ (Nat.mod_lt x pos) (Nat.mod_lt y pos)
      exact ⟨p,H _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩⟩
  | succ r ih =>
    cases t with
    | zero => exact w
    | succ t =>
      intro i j hi hj
      obtain ⟨p,H⟩ := w i j hi hj
      exact ⟨p,ih H⟩

theorem ignore {t S} (w : g.win t t S) (r : Nat) : g.win r t S := by
  induction t generalizing r S with
  | zero => cases r <;> exact w
  | succ t ih =>
    cases r with
    | zero =>
      have pos : 0 < g.b := by have := g.many; omega
      intro x y s
      obtain ⟨p,H⟩ := w _ _ (Nat.mod_lt x pos) (Nat.mod_lt y pos)
      exact ⟨p,ih H 0 _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩⟩
    | succ r =>
      intro i j hi hj
      obtain ⟨p,H⟩ := w i j hi hj
      exact ⟨p,ih H r⟩

theorem restrict {r t S T} (w : g.win r t S) (sub : ∀ x y, T x y → S x y) :
    g.win r t T := by
  induction r generalizing t S T with
  | zero => exact fun x y h => w x y (sub x y h)
  | succ r ih =>
    cases t with
    | zero => exact fun x y h => w x y (sub x y h)
    | succ t =>
      intro i j hi hj
      obtain ⟨p,H⟩ := w i j hi hj
      refine ⟨p,ih H ?_⟩
      rintro _ _ ⟨x,y,s,a,b,rfl,rfl⟩
      exact ⟨x,y,sub x y s,a,b,rfl,rfl⟩

theorem later {r t s} (h : g.D r t) (le : r ≤ s) : g.D s (t+(s-r)) := by
  induction le with
  | refl => simpa using h
  | @step n hn ih =>
    have z : r ≤ n := hn
    rw [show t+(n+1-r)=t+(n-r)+1 by omega]
    intro i j hi hj
    refine ⟨g.fixed,g.restrict ih ?_⟩
    rintro _ _ ⟨x,y,s,_,_,rfl,rfl⟩
    simp only [starts,interval,Nat.zero_add] at *
    exact ⟨Nat.zero_le _,g.inDeck x,Nat.zero_le _,g.inDeck y,
      fun e => s.2.2.2.2 (g.distinct s.2.1 s.2.2.2.1 e)⟩

theorem endpoint {k t} (h : g.b*g.q ≤ g.b^(k+1)) :
    g.D k t ↔ g.reports t := by
  constructor
  · intro w
    apply g.simulate w
    unfold Thin starts interval
    intros
    omega
  · exact fun w => g.ignore w k

theorem increments {r a b : Nat} (h : Minimum (g.D r) a)
    (h' : Minimum (g.D (r+1)) b) : a ≤ b ∧ b ≤ a+1 := by
  refine ⟨h.2 _ (g.earlier h'.1),h'.2 _ ?_⟩
  simpa using g.later h.1 (Nat.le_succ r)

theorem localization {k F R} (h : g.b*g.q ≤ g.b^(k+1))
    (f : Minimum (g.D 0) F) (w : Minimum g.reports R) :
    F ≤ R ∧ R ≤ F+k := by
  refine ⟨f.2 _ (g.ignore w.1 0),w.2 _ ((g.endpoint h).mp ?_)⟩
  simpa using g.later f.1 (Nat.zero_le k)

theorem saturation {k F} (h : g.b*g.q ≤ g.b^(k+1))
    (f : Minimum (g.D 0) F) (w : Minimum g.reports (F+k)) (r : Nat) :
    Minimum (g.D r) (F+min r k) := by
  constructor
  · by_cases e : r ≤ k
    · rw [Nat.min_eq_left e]
      simpa using g.later f.1 (Nat.zero_le r)
    · rw [Nat.min_eq_right (by omega : k ≤ r)]
      exact g.ignore w.1 r
  · intro t a
    have p := Nat.pow_le_pow_right (by have := g.many; omega : 0 < g.b)
      (show k+1 ≤ max r k + 1 by omega)
    have := w.2 _ ((g.endpoint (Nat.le_trans h p)).mp
      (g.later a (Nat.le_max_left r k)))
    omega

#print axioms saturation
end Game
end Penalty
