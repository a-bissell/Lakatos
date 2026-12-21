import Std

namespace Penalty

-- Positive-row coordinates. m is half a pile, so N = 6*m.
def step (m a x : Nat) := 2*m*a + x/3

def legal (i j a b : Nat) : Prop :=
  a < 3 ∧ b < 3 ∧ (i = j ↔ a = b)

def Reach (m : Nat) : Nat → Nat → Nat → Prop
  | 0, x, y => x = 0 ∧ y = 3*m
  | t+1, x, y => ∃ a b, legal (x%3) (y%3) a b ∧
      Reach m t (step m a x) (step m b y)

def Full (m t : Nat) := ∀ x y, x < 6*m → y < 6*m → x ≠ y → Reach m t x y

abbrev Belief := Nat → Nat → Prop

def after (m : Nat) (S : Belief) (i j a b : Nat) : Belief :=
  fun u v => ∃ x y, S x y ∧ x%3 = i ∧ y%3 = j ∧ step m a x = u ∧ step m b y = v

def Win (m : Nat) : Nat → Belief → Prop
  | 0, S => ∀ x y, S x y → x = 0 ∧ y = 3*m
  | t+1, S => ∀ i j : Nat, i < 3 → j < 3 →
      ∃ a b, legal i j a b ∧ Win m t (after m S i j a b)

def interval (l n : Nat) : Belief :=
  fun x y => l ≤ x ∧ x < l+n ∧ l ≤ y ∧ y < l+n ∧ x ≠ y

def Reports (m t : Nat) := Win m t (interval 0 (6*m))

theorem step_lt {m a x : Nat} (ha : a < 3) (hx : x < 6*m) :
    step m a x < 6*m := by
  unfold step
  have := Nat.mul_le_mul_left (2*m) (show a ≤ 2 by omega)
  omega

theorem single {m t S x y} (h : Win m t S) (s : S x y) : Reach m t x y := by
  induction t generalizing S x y with
  | zero => exact h x y s
  | succ t ih =>
    obtain ⟨a,b,L,H⟩ := h (x%3) (y%3) (by omega) (by omega)
    exact ⟨a,b,L,ih H ⟨x,y,s,rfl,rfl,rfl,rfl⟩⟩

theorem window {m t x y : Nat} (p : 3^t ≤ 2*m+1)
    (hx : x < 6*m) (hy : y < 6*m) (h : Reach m t x y) :
    x < 3^t ∧ 3*m ≤ y ∧ y < 3*m + 3^t := by
  induction t generalizing x y with
  | zero => simp [Reach] at h; simp [h]
  | succ t ih =>
    rw [Nat.pow_succ] at p ⊢
    obtain ⟨a,b,⟨ha,hb,_⟩,H⟩ := h
    have W := ih (by omega) (step_lt ha hx) (step_lt hb hy) H
    unfold step at W
    have hb' : b = 1 := by
      have : b = 0 ∨ b = 1 ∨ b = 2 := by omega
      rcases this with rfl | rfl | rfl <;> try simp only [Nat.mul_zero, Nat.mul_one] at W
      all_goals omega
    subst b
    simp at W
    omega


def Gap (p x y : Nat) := x+p=y ∨ y+p=x ∨ x+2*p=y ∨ y+2*p=x

theorem contract {m t r x y : Nat} (g : Gap (3^r) x y)
    (hx : x < 6*m) (hy : y < 6*m) (h : Reach m (t+r) x y) :
    ∃ u v, u < 6*m ∧ v < 6*m ∧ Gap 1 u v ∧ Reach m t u v := by
  induction r generalizing x y with
  | zero => exact ⟨x,y,hx,hy,g,h⟩
  | succ r ih =>
    obtain ⟨a,b,⟨ha,hb,E⟩,H⟩ := h
    unfold Gap at g
    rw [Nat.pow_succ] at g
    have e : a = b := E.mp (by omega)
    subst b
    refine ih ?_ (step_lt ha hx) (step_lt hb hy) H
    unfold Gap step
    omega

theorem blocked {m k x y : Nat} (eq : 3^k = 2*m+1) (hm : 4 ≤ m)
    (hx : x < 6*m) (hy : y < 6*m) (g : Gap (3^k) x y) :
    ¬ Reach m (k+k) x y := by
  intro h
  obtain ⟨u,v,hu,hv,G,H⟩ := contract g hx hy h
  have := window (by omega : 3^k ≤ 2*m+1) hu hv H
  unfold Gap at G
  omega

theorem full_lower {m k : Nat} (eq : 3^k = 2*m+1) (hm : 4 ≤ m) :
    ¬ Full m (k+k) := by
  intro h
  exact blocked eq hm (x := 0) (y := 3^k) (by omega) (by omega)
    (Or.inl (by omega)) (h _ _ (by omega) (by omega) (by omega))

-- Any nine consecutive cards contain two columns with three common rows.
theorem columns (l : Nat) :
    ∃ i j r : Nat, i < 3 ∧ j < 3 ∧ i ≠ j ∧
      l ≤ 3*r+i ∧ 3*r+i+6 < l+9 ∧ l ≤ 3*r+j ∧ 3*r+j+6 < l+9 := by
  by_cases h : l%3 = 2
  · exact ⟨0,1,l/3+1,by omega,by omega,by omega,by omega,by omega,by omega,by omega⟩
  · exact ⟨1,2,l/3,by omega,by omega,by omega,by omega,by omega,by omega,by omega⟩


theorem forceGap {m k l : Nat} {S : Belief} (eq : 3^k = 2*m+1) (hm : 4 ≤ m)
    (bound : l+9 ≤ 6*m) (sub : ∀ x y, interval l 9 x y → S x y) :
    ¬ Win m (k+k+1) S := by
  intro h
  obtain ⟨i,j,r,hi,hj,ne,i1,i2,j1,j2⟩ := columns l
  obtain ⟨a,b,⟨ha,hb,E⟩,H⟩ := h i j hi hj
  have ab : a ≠ b := fun e => ne (E.mpr e)
  let x := 3*(r+a)+i
  let y := 3*(r+b)+j
  have xi : x%3=i := by unfold x; omega
  have yj : y%3=j := by unfold y; omega
  have I : interval l 9 x y := by unfold interval x y; omega
  have G : Gap (3^k) (step m a x) (step m b y) := by
    unfold Gap step x y
    have A : a=0 ∨ a=1 ∨ a=2 := by omega
    have B : b=0 ∨ b=1 ∨ b=2 := by omega
    rcases A with rfl|rfl|rfl <;> rcases B with rfl|rfl|rfl <;> omega
  unfold interval at I
  exact blocked eq hm (step_lt ha (by omega)) (step_lt hb (by omega)) G
    (single H ⟨x,y,sub x y I,xi,yj,rfl,rfl⟩)

theorem delay {m k : Nat} (eq : 3^k = 2*m+1) (hm : 4 ≤ m)
    (r l : Nat) (S : Belief) (bound : l+8*3^r+1 ≤ 6*m)
    (sub : ∀ x y, interval l (8*3^r+1) x y → S x y) :
    ¬ Win m (k+k+1+r) S := by
  induction r generalizing l S with
  | zero => exact forceGap eq hm bound sub
  | succ r ih =>
    intro h
    obtain ⟨a,b,⟨ha,_,E⟩,H⟩ := h (l%3) (l%3) (by omega) (by omega)
    have := E.mp rfl
    subst b
    rw [Nat.pow_succ] at bound sub
    let L := step m a l
    have endpt := step_lt ha (x := l+3*(8*3^r)) (m := m) (by omega)
    refine ih L _ ?_ ?_ H
    · unfold L step at *
      omega
    · intro u v I
      let x := l + 3*(u-L)
      let y := l + 3*(v-L)
      unfold interval at I
      refine ⟨x,y,sub x y ?_,?_,?_,?_,?_⟩
      · unfold interval x y; omega
      · unfold x; omega
      · unfold y; omega
      · unfold x L step at *; omega
      · unfold y L step at *; omega

theorem reports_lower {m k : Nat} (eq : 3^k = 2*m+1) (hk : 3 ≤ k) :
    ¬ Reports m (3*k) := by
  obtain ⟨r,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (show k ≠ 0 by omega)
  have big : 9 ≤ 3^r := Nat.pow_le_pow_right (by decide : 0 < 3) (by omega : 2 ≤ r)
  have e := eq
  rw [Nat.pow_succ] at e
  unfold Reports
  rw [show 3*(r+1) = (r+1)+(r+1)+1+r by omega]
  apply delay eq (by omega) r 0 _ (by omega)
  unfold interval
  intros
  omega


theorem mono {m t S T} (w : Win m t S) (sub : ∀ x y, T x y → S x y) :
    Win m t T := by
  induction t generalizing S T with
  | zero => exact fun x y h => w x y (sub x y h)
  | succ t ih =>
    intro i j hi hj
    obtain ⟨a,b,L,H⟩ := w i j hi hj
    refine ⟨a,b,L,ih H ?_⟩
    rintro u v ⟨x,y,s,i',j',u',v'⟩
    exact ⟨x,y,sub x y s,i',j',u',v'⟩

theorem emptyWin {m t S} (e : ∀ x y, ¬ S x y) : Win m t S := by
  induction t generalizing S with
  | zero => exact fun x y h => False.elim (e x y h)
  | succ t ih =>
    intro i j hi hj
    refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,ih ?_⟩
    rintro u v ⟨x,y,s,_⟩
    exact e x y s

theorem known {m t x y S} (h : Reach m t x y)
    (sub : ∀ u v, S u v → u=x ∧ v=y) : Win m t S := by
  induction t generalizing x y S with
  | zero =>
    intro u v s
    obtain ⟨rfl,rfl⟩ := sub u v s
    exact h
  | succ t ih =>
    obtain ⟨a,b,L,H⟩ := h
    intro i j hi hj
    by_cases E : x%3=i ∧ y%3=j
    · obtain ⟨rfl,rfl⟩ := E
      refine ⟨a,b,L,ih H ?_⟩
      rintro u v ⟨p,q,s,_,_,rfl,rfl⟩
      obtain ⟨rfl,rfl⟩ := sub p q s
      exact ⟨rfl,rfl⟩
    · refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,emptyWin ?_⟩
      rintro u v ⟨p,q,s,hp,hq,_⟩
      obtain ⟨rfl,rfl⟩ := sub p q s
      exact E ⟨hp,hq⟩

def valid (m : Nat) (S : Belief) := ∀ x y, S x y → interval 0 (6*m) x y

theorem fixed_valid {m i j : Nat} {S} (hi : i < 3) (hj : j < 3)
    (h : valid m S) : valid m (after m S i j i j) := by
  rintro _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩
  have v := h x y s
  unfold interval at *
  have L := step_lt hi (m := m) (x := x) (by omega)
  have R := step_lt hj (m := m) (x := y) (by omega)
  refine ⟨by omega,by omega,by omega,by omega,?_⟩
  unfold step
  by_cases E : x%3 = y%3
  · rw [E]; omega
  rcases (show x%3 < y%3 ∨ y%3 < x%3 by omega) with e | e
  · have := Nat.mul_le_mul_left (2*m) (show x%3+1 ≤ y%3 by omega)
    rw [Nat.mul_add,Nat.mul_one] at this
    omega
  · have := Nat.mul_le_mul_left (2*m) (show y%3+1 ≤ x%3 by omega)
    rw [Nat.mul_add,Nat.mul_one] at this
    omega

def Thin (S : Belief) (d : Nat) :=
  ∀ x y u v, S x y → S u v → x < u+d ∧ y < v+d

theorem localize {m t : Nat} (f : Full m (t+1)) (r : Nat) (S : Belief)
    (V : valid m S) (D : Thin S (3^(r+1))) : Win m (t+1+r) S := by
  induction r generalizing S with
  | zero =>
    intro i j hi hj
    by_cases E : ∃ x y, S x y ∧ x%3=i ∧ y%3=j
    · obtain ⟨x,y,s,rfl,rfl⟩ := E
      have v := V x y s
      unfold interval at v
      obtain ⟨a,b,L,H⟩ := f x y (by omega) (by omega) (by omega)
      refine ⟨a,b,L,known H ?_⟩
      rintro _ _ ⟨u,w,s',e1,e2,rfl,rfl⟩
      have := D x y u w s s'
      have := D u w x y s' s
      have ex : u = x := by omega
      have ey : w = y := by omega
      subst u w
      exact ⟨rfl,rfl⟩
    · refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,emptyWin ?_⟩
      rintro _ _ ⟨x,y,s,hx,hy,_⟩
      exact E ⟨x,y,s,hx,hy⟩
  | succ r ih =>
    intro i j hi hj
    refine ⟨i,j,⟨hi,hj,Iff.rfl⟩,ih _ (fixed_valid hi hj V) ?_⟩
    rintro _ _ _ _ ⟨x,y,s,e1,e2,rfl,rfl⟩ ⟨u,v,s',e3,e4,rfl,rfl⟩
    have h := D x y u v s s'
    rw [Nat.pow_succ _ (r+1)] at h
    unfold step
    omega


theorem padReports {m t u} (w : Reports m t) (le : t ≤ u) : Reports m u := by
  induction le with
  | refl => exact w
  | step _ ih =>
    intro i j hi hj
    exact ⟨i,j,⟨hi,hj,Iff.rfl⟩,mono ih (fixed_valid hi hj (fun _ _ h => h))⟩

theorem padFull {m t u} (w : Full m t) (le : t ≤ u) : Full m u := by
  induction le with
  | refl => exact w
  | step _ ih =>
    intro x y hx hy ne
    have H := fixed_valid (m := m) (S := interval 0 (6*m))
      (show x%3 < 3 by omega) (show y%3 < 3 by omega) (fun _ _ h => h)
      (step m (x%3) x) (step m (y%3) y)
      ⟨x,y,by unfold interval; omega,rfl,rfl,rfl,rfl⟩
    unfold interval at H
    exact ⟨x%3,y%3,⟨by omega,by omega,Iff.rfl⟩,ih _ _ (by omega) (by omega) (by omega)⟩

def Minimum (P : Nat → Prop) (d : Nat) := P d ∧ ∀ t, P t → d ≤ t

theorem depths_of_full {k m : Nat} (hk : 3 ≤ k) (eq : 3^k = 2*m+1)
    (f : Full m (2*k+1)) :
    Minimum (Full m) (2*k+1) ∧ Minimum (Reports m) (3*k+1) := by
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  refine ⟨⟨f,?_⟩,?_,?_⟩
  · intro t h
    apply Nat.le_of_not_gt
    intro small
    exact full_lower eq (by omega) (padFull h (by omega))
  · rw [show 3*k+1 = 2*k+1+k by omega]
    apply localize f k _ (fun _ _ h => h)
    rw [Nat.pow_succ]
    unfold Thin interval
    intros
    omega
  · intro t h
    apply Nat.le_of_not_gt
    intro small
    exact reports_lower eq hk (padReports h (by omega))

#print axioms reports_lower
#print axioms depths_of_full


def Tr : Nat → Int → Int → Prop
  | 0, x, y => x = 0 ∧ y = 0
  | t+1, x, y => x%3 ≠ y%3 ∧ Tr t (x/3) (y/3)

theorem trAdd {t : Nat} {x y a b : Int} (h : Tr t x y)
    (ha : 0 ≤ a ∧ a < 3) (hb : 0 ≤ b ∧ b < 3) (ne : a ≠ b) :
    Tr (t+1) (a+3*x) (b+3*y) := by
  rw [Tr, show (a+3*x)/3=x by omega, show (b+3*y)/3=y by omega]
  exact ⟨by omega,h⟩

theorem suffix (m t x y : Nat) (h : Tr t x y) : Reach m t x (3*m+y) := by
  induction t generalizing x y with
  | zero => simp [Tr] at h; simp [Reach,h]
  | succ t ih =>
    rw [Tr] at h
    refine ⟨0,1,⟨by decide,by decide,by omega⟩,?_⟩
    rw [show step m 0 x=x/3 by simp [step],
        show step m 1 (3*m+y)=3*m+y/3 by unfold step; omega]
    apply ih
    simpa using h.2

theorem finish {m t x y : Nat} {w : Int}
    (sg : w = y+3*(m:Int) ∨ w = y-3*(m:Int))
    (h : Tr (t+1) x w) : Reach m (t+1) x y := by
  rw [Tr] at h
  have hw : 0 ≤ w := by
    have nonneg : ∀ n a b, Tr n a b → 0 ≤ b := by
      intro n
      induction n with
      | zero => simp [Tr]
      | succ n ih =>
        intro a b H
        rw [Tr] at H
        have := ih _ _ H.2
        omega
    have := nonneg _ _ _ h.2
    omega
  have T : Reach m t (step m 0 x) (3*m+w.toNat/3) := by
    simp only [step,Nat.mul_zero,Nat.zero_add]
    apply suffix
    simpa [Int.toNat_of_nonneg hw] using h.2
  rcases sg with e|e
  · refine ⟨0,2,⟨by decide,by decide,by omega⟩,?_⟩
    rwa [show step m 2 y=3*m+w.toNat/3 by unfold step; omega]
  · refine ⟨0,1,⟨by decide,by decide,by omega⟩,?_⟩
    rwa [show step m 1 y=3*m+w.toNat/3 by unfold step; omega]

def Run (m : Nat) : Nat → Nat → Nat → Nat → Nat → Prop
  | 0, x, y, z, t => x=z ∧ y=t
  | n+1, x, y, z, t => ∃ a b, legal (x%3) (y%3) a b ∧
      Run m n (step m a x) (step m b y) z t

theorem runThen {m n x y z t r : Nat} (h : Run m n x y z t) (f : Reach m r z t) :
    Reach m (r+n) x y := by
  induction n generalizing x y with
  | zero => obtain ⟨rfl,rfl⟩ := h; exact f
  | succ n ih => obtain ⟨a,b,L,H⟩ := h; exact ⟨a,b,L,ih H⟩

structure St where
  c : Int
  d : Int
  s : Int
  h : Int
  j : Int
  u : Int
  w : Int
  e : Bool

def Good (n : Nat) (X Y : Int) (q : St) : Prop :=
  ∀ (m x y : Nat) (r A B : Int), 2*(m:Int)+1 = 3^n*r →
    (x:Int)/3 = 3^n*A + X + q.h → (y:Int)/3 = 3^n*B + Y + q.j →
    (x%3=y%3 ↔ q.e=true) →
    ∃ (z t : Nat) (f g c d : Int), Run m n x y z t ∧ Tr n f g ∧
      c/3=q.c ∧ d/3=q.d ∧ c%3 ≠ d%3 ∧ (q.s = 1 ∨ q.s = -1) ∧
      (z:Int) = 3*A+3*r*(f-q.u)+c ∧
      2*(t:Int) = 6*B+6*r*(g-q.w)-3*r*q.s*(3^n-1)+2*d


def Edge (p : Option St) (i j a b : Nat) (q : St) : Prop :=
  let X := (i:Int)-a+q.h
  let Y := (j:Int)-b+q.j
  let L := (a:Int)+q.u
  let R := (b:Int)+q.w+q.s
  a < 3 ∧ b < 3 ∧ (a=b ↔ q.e=true) ∧ L%3 ≠ R%3 ∧
  match p with
  | none => L/3=0 ∧ R/3=0 ∧ X%3 ≠ Y%3 ∧ X/3=q.c ∧ Y/3=q.d ∧ (q.s=1 ∨ q.s= -1)
  | some t => L/3=t.u ∧ R/3=t.w ∧ X/3=t.h ∧ Y/3=t.j ∧
      (X%3=Y%3 ↔ t.e=true) ∧ t.c=q.c ∧ t.d=q.d ∧ t.s=q.s

instance (p : Option St) (i j a b : Nat) (q : St) : Decidable (Edge p i j a b q) := by
  cases p <;> unfold Edge <;> dsimp only <;> infer_instance

theorem stepInt (m a x : Nat) : (step m a x : Int) =
    (2*(m:Int)+1)*a+(x:Int)/3-a := by
  simp [step]
  grind

theorem topGood {i j a b : Nat} {q : St} (E : Edge none i j a b q) :
    Good 1 i j q := by
  intro m x y r A B scale hx hy he
  obtain ⟨ha,hb,eq,ne,L,R,D,c,d,s⟩ := E
  refine ⟨step m a x,step m b y,a+q.u,b+q.w+q.s,(i:Int)-a+q.h,(j:Int)-b+q.j,
    ⟨a,b,⟨ha,hb,he.trans eq.symm⟩,rfl,rfl⟩,⟨ne,L,R⟩,c,d,D,s,?_,?_⟩
  all_goals rw [stepInt]; simp only [Int.pow_one] at *; grind

theorem moreGood {n i j a b : Nat} {X Y : Int} {p q : St}
    (G : Good (n+1) X Y p) (E : Edge (some p) i j a b q) :
    Good (n+1+1) (3*X+i) (3*Y+j) q := by
  intro m x y r A B scale hx hy he
  obtain ⟨ha,hb,eq,ne,L,R,H,J,F,C,D,S⟩ := E
  have px : (step m a x : Int) = 3*(3^(n+1)*(A+r*a)+X)+((i:Int)-a+q.h) := by
    rw [stepInt, scale]
    rw [Int.pow_succ _ (n+1)] at hx
    rw [Int.pow_succ _ (n+1)]
    grind
  have py : (step m b y : Int) = 3*(3^(n+1)*(B+r*b)+Y)+((j:Int)-b+q.j) := by
    rw [stepInt, scale]
    rw [Int.pow_succ _ (n+1)] at hy
    rw [Int.pow_succ _ (n+1)]
    grind
  obtain ⟨z,t,f,g,c,d,run,tr,hc,hd,diff,sg,hz,ht⟩ :=
    G m (step m a x) (step m b y) (3*r) (A+r*a) (B+r*b)
      (by rw [scale,Int.pow_succ _ (n+1)]; grind)
      (by omega) (by omega) (by
        rw [← Int.ofNat_inj,Int.natCast_emod,Int.natCast_emod,px,py]
        apply Iff.trans _ F
        omega)
  refine ⟨z,t,(a:Int)+q.u-3*p.u+3*f,(b:Int)+q.w+q.s-3*p.w+3*g,c,d,
    ⟨a,b,⟨ha,hb,he.trans eq.symm⟩,run⟩,trAdd tr (by omega) (by omega) (by omega),
    by omega,by omega,diff,by omega,?_,?_⟩
  · grind
  · rw [ht,S,Int.pow_succ _ (n+1)]
    grind


def st (v : Nat) : St :=
  ⟨((v/192%2:Nat):Int)-1,((v/96%2:Nat):Int)-1,2*((v/48%2:Nat):Int)-1,
   ((v/24%2:Nat):Int)-1,((v/12%2:Nat):Int)-1,((v/6%2:Nat):Int)-1,
   ((v/2%3:Nat):Int)-1,v%2==1⟩

structure Node where
  level : Nat
  same : Bool
  mx : Bool
  my : Bool
  states : List Nat
  routes : List Nat

inductive Tree where
  | leaf (v : Node)
  | fork (l r : Tree)

def Tree.get : Tree → Nat → Node
  | .leaf v, _ => v
  | .fork l r, k => if k%2=0 then l.get (k/2) else r.get (k/2)

def follows (v : Node) (i j : Nat) : List Nat → Nat → Bool
  | [], _ => true
  | q::qs, w =>
    let p := w/9%384
    let a := w/3%3
    let b := w%3
    (if v.level=0 then decide (Edge none i j a b (st q)) else
      (v.states.contains p && decide (Edge (some (st p)) i j a b (st q)))) &&
    follows v i j qs (w/3456)

def terminal (e : Bool) (z : Nat) : Bool :=
  let q := st z
  q.h==0 && q.j==0 && q.u==q.c && q.w==q.d && q.e==e

def accept (v : Node) : Bool :=
  v.level != 3 || v.mx || v.my ||
    (v.states.any (terminal false) && (v.same || v.states.any (terminal true)))

def route (v : Node) (d : Nat) := v.routes[d]?.getD 0

def nextNode (T : Tree) (v : Node) (d : Nat) := T.get (route v d % 2048)

def checkOne (T : Tree) (v : Node) (d : Nat) : Bool :=
  let i := d/3
  let j := d%3
  let t := nextNode T v d
  t.level == min 3 (v.level+1) &&
    t.same == (v.same && i==j) && t.mx == (v.mx && i==2) && t.my == (v.my && j==2) &&
    follows v i j t.states (route v d / 2048)

def checkNode (T : Tree) (v : Node) : Bool :=
  accept v && [0,1,2,3,4,5,6,7,8].all (checkOne T v)

def checkTree (T : Tree) : Tree → Bool
  | .leaf v => checkNode T v
  | .fork l r => checkTree T l && checkTree T r

end Penalty