import Penalty

namespace Penalty

def deal (m a x : Nat) := 2*m*a + (2*m-1-x/3)

def update (m : Nat) (S : Belief) (i j a b : Nat) : Belief :=
  fun u v => ∃ x y, S x y ∧ x%3=i ∧ y%3=j ∧ deal m a x=u ∧ deal m b y=v

def Physical (m : Nat) : Nat → Belief → Prop
  | 0, S => ∀ x y, S x y → x=0 ∧ y=3*m
  | t+1, S => ∀ i j : Nat, i<3 → j<3 →
    ∃ a b, legal i j a b ∧ Physical m t (update m S i j a b)

def physicalReports (m t : Nat) := Physical m t (interval 0 (6*m))
def physicalFull (m t : Nat) := ∀ x y, x<6*m → y<6*m → x≠y →
  Physical m t (fun u v => u=x ∧ v=y)

def view (n t x : Nat) := if t%2=0 then x else n-1-x

theorem invert {n x : Nat} (t : Nat) (h : x<n) :
    view n t x < n ∧ view n t (view n t x) = x := by
  unfold view; split <;> omega

theorem relabel {i j a b : Nat} (t : Nat) (hi : i<3) (hj : j<3)
    (h : legal i j a b) :
    legal (view 3 (t+1) i) (view 3 (t+1) j) (view 3 t a) (view 3 t b) := by
  unfold legal view at *
  split <;> split <;> omega

theorem reflectDeal {m a x : Nat} (t : Nat) (hx : x<6*m) (ha : a<3) :
    deal m a x < 6*m ∧
    view (6*m) (t+1) x % 3 = view 3 (t+1) (x%3) ∧
    view (6*m) t (deal m a x) = step m (view 3 t a) (view (6*m) (t+1) x) := by
  unfold deal view step
  rcases (show a=0 ∨ a=1 ∨ a=2 by omega) with rfl|rfl|rfl <;>
    split <;> split <;> simp <;> omega

def Link (m t : Nat) (S T : Belief) :=
  (∀ x y, S x y → x<6*m ∧ y<6*m ∧ T (view (6*m) t x) (view (6*m) t y)) ∧
  ∀ u v, T u v → ∃ x y, S x y ∧ view (6*m) t x=u ∧ view (6*m) t y=v

theorem linkStep {m t S T i j a b} (H : Link m (t+1) S T)
    (hi : i<3) (hj : j<3) (L : legal i j a b) :
    Link m t (update m S i j a b)
      (after m T (view 3 (t+1) i) (view 3 (t+1) j) (view 3 t a) (view 3 t b)) := by
  constructor
  · rintro _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩
    obtain ⟨hx,hy,h⟩ := H.1 x y s
    obtain ⟨a1,a2,a3⟩ := reflectDeal t hx L.1
    obtain ⟨b1,b2,b3⟩ := reflectDeal t hy L.2.1
    exact ⟨a1,b1,_,_,h,a2,b2,a3.symm,b3.symm⟩
  · rintro _ _ ⟨u,v,h,e,f,rfl,rfl⟩
    obtain ⟨x,y,s,rfl,rfl⟩ := H.2 _ _ h
    obtain ⟨hx,hy,_⟩ := H.1 x y s
    obtain ⟨_,a2,a3⟩ := reflectDeal t hx L.1
    obtain ⟨_,b2,b3⟩ := reflectDeal t hy L.2.1
    rw [a2] at e
    rw [b2] at f
    refine ⟨_,_,⟨x,y,s,?_,?_,rfl,rfl⟩,a3,b3⟩
    · unfold view at e; split at e <;> omega
    · unfold view at f; split at f <;> omega



theorem transfer {m t S T} (H : Link m t S T) : Physical m t S ↔ Win m t T := by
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

theorem reportEq (m : Nat) : physicalReports m = Reports m := by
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

theorem point {m t x y : Nat} (hx : x<6*m) (hy : y<6*m) :
    Physical m t (fun u v => u=x ∧ v=y) ↔
      Reach m t (view (6*m) t x) (view (6*m) t y) := by
  have H : Link m t (fun u v => u=x ∧ v=y)
      (fun u v => u=view (6*m) t x ∧ v=view (6*m) t y) := by
    constructor
    · rintro _ _ ⟨rfl,rfl⟩; exact ⟨hx,hy,rfl,rfl⟩
    · rintro _ _ ⟨rfl,rfl⟩; exact ⟨_,_,⟨rfl,rfl⟩,rfl,rfl⟩
  rw [transfer H]
  exact ⟨fun h => single h ⟨rfl,rfl⟩, fun h => known h (fun _ _ s => s)⟩

theorem fullEq (m : Nat) : physicalFull m = Full m := by
  funext t
  apply propext
  constructor
  · intro h x y hx hy ne
    have X := (invert t hx).1
    have Y := (invert t hy).1
    have R := (point (t:=t) X Y).mp (h _ _ X Y (by unfold view; split <;> omega))
    rwa [(invert t hx).2,(invert t hy).2] at R
  · intro h x y hx hy ne
    exact (point hx hy).mpr (h _ _ (invert t hx).1 (invert t hy).1
      (by unfold view; split <;> omega))


-- An order assigns a different rank to each pile and uses all ranks.
def order (p : Fin 3 → Fin 3) :=
  (∀ i j, p i = p j → i = j) ∧ ∀ a, ∃ i, p i = a

def triple (a b c : Fin 3) (i : Fin 3) := if i=0 then a else if i=1 then b else c

theorem extendRanks : ∀ i j a b : Fin 3, (i=j ↔ a=b) →
    ∃ p : Fin 3 → Fin 3, order p ∧ p i=a ∧ p j=b := by
  have all : ∀ i j a b : Fin 3, (i=j ↔ a=b) →
      ∃ u v w : Fin 3, ((∀ x y, triple u v w x = triple u v w y → x=y) ∧
      ∀ r, ∃ x, triple u v w x = r) ∧ triple u v w i=a ∧ triple u v w j=b := by
    decide +kernel
  intro i j a b h
  obtain ⟨u,v,w,H⟩ := all i j a b h
  exact ⟨_,H⟩

theorem legal_iff_order {i j a b : Nat} (hi : i<3) (hj : j<3) :
    legal i j a b ↔ ∃ p : Fin 3 → Fin 3, order p ∧
      (p ⟨i,hi⟩).val=a ∧ (p ⟨j,hj⟩).val=b := by
  constructor
  · rintro ⟨ha,hb,e⟩
    obtain ⟨p,H,A,B⟩ := extendRanks ⟨i,hi⟩ ⟨j,hj⟩ ⟨a,ha⟩ ⟨b,hb⟩ (by simpa [Fin.ext_iff])
    exact ⟨p,H,congrArg Fin.val A,congrArg Fin.val B⟩
  · rintro ⟨p,H,rfl,rfl⟩
    refine ⟨(p _).isLt,(p _).isLt,?_,?_⟩
    · intro e; subst j; rfl
    · intro e; exact congrArg Fin.val (H.1 _ _ (Fin.ext e))

end Penalty
