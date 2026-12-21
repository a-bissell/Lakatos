import Physical

namespace Penalty.Targets

-- Arbitrary ordered targets A,B. Signed residue, with the clockwise
-- and counterclockwise inequalities stated separately.
def offset (m P A B : Nat) : Int :=
  ((P:Int)*((B:Int)-A)) % (6*(m:Int))

def Far (m P A B : Nat) : Prop :=
  (P:Int)+2 ≤ offset m P A B ∧ offset m P A B ≤ 6*(m:Int)-P-2

def Reach (A B m : Nat) : Nat → Nat → Nat → Prop
  | 0, x, y => x = A ∧ y = B
  | t+1, x, y => ∃ a b, legal (x%3) (y%3) a b ∧
      Reach A B m t (step m a x) (step m b y)

def Full (A B m t : Nat) := ∀ x y, x < 6*m → y < 6*m → x ≠ y → Reach A B m t x y

def Win (A B m : Nat) : Nat → Belief → Prop
  | 0, S => ∀ x y, S x y → x = A ∧ y = B
  | t+1, S => ∀ i j : Nat, i < 3 → j < 3 →
      ∃ a b, legal i j a b ∧ Win A B m t (after m S i j a b)

def Reports (A B m t : Nat) := Win A B m t (interval 0 (6*m))

def Physical (A B m : Nat) : Nat → Belief → Prop
  | 0, S => ∀ x y, S x y → x=A ∧ y=B
  | t+1, S => ∀ i j : Nat, i<3 → j<3 →
    ∃ a b, legal i j a b ∧ Physical A B m t (update m S i j a b)

def physicalReports (A B m t : Nat) := Physical A B m t (interval 0 (6*m))
def physicalFull (A B m t : Nat) := ∀ x y, x<6*m → y<6*m → x≠y →
  Physical A B m t (fun u v => u=x ∧ v=y)

theorem single {A B m t S x y} (h : Win A B m t S) (s : S x y) : Reach A B m t x y := by
  induction t generalizing S x y with
  | zero => exact h x y s
  | succ t ih =>
    obtain ⟨a,b,L,H⟩ := h (x%3) (y%3) (by omega) (by omega)
    exact ⟨a,b,L,ih H ⟨x,y,s,rfl,rfl,rfl,rfl⟩⟩

theorem contract {A B m t r x y : Nat} (g : Gap (3^r) x y)
    (hx : x < 6*m) (hy : y < 6*m) (h : Reach A B m (t+r) x y) :
    ∃ u v, u < 6*m ∧ v < 6*m ∧ Gap 1 u v ∧ Reach A B m t u v := by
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

-- The last t moves put the two inputs in translated cyclic windows.
theorem windows {A B m t x y} (w : Reach A B m t x y) :
    ∃ e f z : Int, 0 ≤ e ∧ e < (3^t:Nat) ∧ 0 ≤ f ∧ f < (3^t:Nat) ∧
      ((3^t:Nat):Int)*((B:Int)-A) = (y:Int)-x+e-f+6*(m:Int)*z := by
  induction t generalizing x y with
  | zero =>
    obtain ⟨rfl,rfl⟩ := w
    exact ⟨0,0,0,by decide,by decide,by decide,by decide,by simp⟩
  | succ t ih =>
    obtain ⟨a,b,_,h⟩ := w
    obtain ⟨e,f,z,he,le,hf,lf,H⟩ := ih h
    refine ⟨3*e+(x:Int)%3,3*f+(y:Int)%3,3*z+(b:Int)-a,by omega,?_,by omega,?_,?_⟩
    · rw [Nat.pow_succ]; omega
    · rw [Nat.pow_succ]; omega
    have hx := Int.emod_add_mul_ediv (x:Int) 3
    have hy := Int.emod_add_mul_ediv (y:Int) 3
    simp only [step,Int.natCast_add,Int.natCast_mul,Int.natCast_ediv] at H
    rw [Nat.pow_succ,Int.natCast_mul]
    grind

theorem exclude {m P : Nat} {d z v : Int}
    (h : d=v+6*(m:Int)*z) (lo : -(P:Int)-2 < v) (hi : v < (P:Int)+2)
    (a : (P:Int)+2 ≤ d % (6*(m:Int))) (b : d % (6*(m:Int)) ≤ 6*(m:Int)-P-2) :
    False := by
  rw [h, Int.add_mul_emod_self_left] at a b
  by_cases pos : 0 ≤ v
  · rw [Int.emod_eq_of_lt pos (by omega)] at a
    omega
  · have t : (v+6*(m:Int)*1) % (6*(m:Int)) = v+6*(m:Int)*1 :=
      Int.emod_eq_of_lt (by omega) (by omega)
    rw [Int.add_mul_emod_self_left] at t
    omega

theorem blocked {A B m k x y : Nat} (far : Far m (3^k) A B)
    (hx : x < 6*m) (hy : y < 6*m) (g : Gap (3^k) x y) :
    ¬ Reach A B m (k+k) x y := by
  intro h
  obtain ⟨u,v,_,_,G,H⟩ := contract g hx hy h
  obtain ⟨e,f,z,he,le,hf,lf,E⟩ := windows H
  unfold Gap at G
  exact exclude E (by omega) (by omega) far.1 far.2

theorem full_lower {A B m k : Nat} (far : Far m (3^k) A B) (eq : 3^k = 2*m+1) (hm : 4 ≤ m) :
    ¬ Full A B m (k+k) := by
  intro h
  exact blocked far (x := 0) (y := 3^k) (by omega) (by omega)
    (Or.inl (by omega)) (h _ _ (by omega) (by omega) (by omega))

theorem forceGap {A B m k l : Nat} {S : Belief} (far : Far m (3^k) A B) (eq : 3^k = 2*m+1)
    (bound : l+9 ≤ 6*m) (sub : ∀ x y, interval l 9 x y → S x y) :
    ¬ Win A B m (k+k+1) S := by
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
  exact blocked far (step_lt ha (by omega)) (step_lt hb (by omega)) G
    (single H ⟨x,y,sub x y I,xi,yj,rfl,rfl⟩)

theorem delay {A B m k : Nat} (far : Far m (3^k) A B) (eq : 3^k = 2*m+1)
    (r l : Nat) (S : Belief) (bound : l+8*3^r+1 ≤ 6*m)
    (sub : ∀ x y, interval l (8*3^r+1) x y → S x y) :
    ¬ Win A B m (k+k+1+r) S := by
  induction r generalizing l S with
  | zero => exact forceGap far eq bound sub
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

theorem reports_lower {A B m k : Nat} (far : Far m (3^k) A B) (eq : 3^k = 2*m+1) (hk : 3 ≤ k) :
    ¬ Reports A B m (3*k) := by
  obtain ⟨r,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (show k ≠ 0 by omega)
  have big : 9 ≤ 3^r := Nat.pow_le_pow_right (by decide : 0 < 3) (by omega : 2 ≤ r)
  have e := eq
  rw [Nat.pow_succ] at e
  unfold Reports
  rw [show 3*(r+1) = (r+1)+(r+1)+1+r by omega]
  apply delay far eq r 0 _ (by omega)
  unfold interval
  intros
  omega


theorem mono {A B m t S T} (w : Win A B m t S) (sub : ∀ x y, T x y → S x y) :
    Win A B m t T := by
  induction t generalizing S T with
  | zero => exact fun x y h => w x y (sub x y h)
  | succ t ih =>
    intro i j hi hj
    obtain ⟨a,b,L,H⟩ := w i j hi hj
    refine ⟨a,b,L,ih H ?_⟩
    rintro u v ⟨x,y,s,i',j',u',v'⟩
    exact ⟨x,y,sub x y s,i',j',u',v'⟩

theorem padReports {A B m t u} (w : Reports A B m t) (le : t ≤ u) : Reports A B m u := by
  induction le with
  | refl => exact w
  | step _ ih =>
    intro i j hi hj
    exact ⟨i,j,⟨hi,hj,Iff.rfl⟩,mono ih (fixed_valid hi hj (fun _ _ h => h))⟩

theorem padFull {A B m t u} (w : Full A B m t) (le : t ≤ u) : Full A B m u := by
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

theorem transfer {A B m t S T} (H : Link m t S T) : Physical A B m t S ↔ Win A B m t T := by
  induction t generalizing S T with
  | zero =>
    constructor
    · intro h u v q
      obtain ⟨x,y,s,rfl,rfl⟩ := H.2 _ _ q
      exact h _ _ s
    · intro h x y s
      exact h _ _ (H.1 _ _ s).2.2
  | succ t ih =>
    constructor
    · intro h i j hi hj
      obtain ⟨a,b,L,F⟩ := h _ _ (invert (t+1) hi).1 (invert (t+1) hj).1
      have R := relabel t (invert (t+1) hi).1 (invert (t+1) hj).1 L
      have W := (ih (linkStep H (invert (t+1) hi).1 (invert (t+1) hj).1 L)).mp F
      rw [(invert (t+1) hi).2,(invert (t+1) hj).2] at R W
      exact ⟨_,_,R,W⟩
    · intro h i j hi hj
      obtain ⟨a,b,L,F⟩ := h _ _ (invert (t+1) hi).1 (invert (t+1) hj).1
      have R := relabel t (invert (t+1) hi).1 (invert (t+1) hj).1 L
      rw [(invert (t+1) hi).2,(invert (t+1) hj).2] at R
      refine ⟨_,_,R,(ih (linkStep H hi hj R)).mpr ?_⟩
      rwa [(invert t L.1).2,(invert t L.2.1).2]

theorem reportEq (A B m : Nat) : physicalReports A B m = Reports A B m := by
  funext t
  apply propext
  apply transfer
  unfold Link interval view
  constructor
  · intro x y s; split <;> omega
  · intro u v s
    split
    · exact ⟨u,v,s,rfl,rfl⟩
    · exact ⟨6*m-1-u,6*m-1-v,by omega,by omega,by omega⟩


theorem toFull {A B m t} (h : physicalFull A B m t) : Full A B m t := by
  intro x y hx hy ne
  have X := (invert t hx).1
  have Y := (invert t hy).1
  let u := view (6*m) t x
  let v := view (6*m) t y
  have H : Link m t (fun a b => a=u ∧ b=v) (fun a b => a=x ∧ b=y) := by
    constructor
    · rintro _ _ ⟨rfl,rfl⟩
      exact ⟨X,Y,(invert t hx).2,(invert t hy).2⟩
    · rintro _ _ ⟨rfl,rfl⟩
      exact ⟨u,v,⟨rfl,rfl⟩,(invert t hx).2,(invert t hy).2⟩
  exact single ((transfer H).mp (h _ _ X Y (by unfold u v view; split <;> omega))) ⟨rfl,rfl⟩

theorem lowerBounds {A B m k : Nat} (hk : 3 ≤ k) (eq : 3^k=2*m+1)
    (far : Far m (3^k) A B) :
    (∀ t, physicalFull A B m t → 2*k+1 ≤ t) ∧
    (∀ t, physicalReports A B m t → 3*k+1 ≤ t) := by
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  rw [reportEq]
  constructor
  · intro t H
    apply Nat.le_of_not_gt
    intro lt
    exact full_lower far eq (by omega) (padFull (toFull H) (by omega))
  · intro t H
    apply Nat.le_of_not_gt
    intro lt
    exact reports_lower far eq hk (padReports H (by omega))

#print axioms lowerBounds
end Penalty.Targets
