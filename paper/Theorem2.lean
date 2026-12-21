import Theorem1
namespace Switch.T2
open T3 T1
set_option maxHeartbeats 3000000
variable {m : Nat}

-- Use signed arithmetic so s = 0 gives (−1)² in the numerator.
def gap (s : Int) := ((s-1)*(s-1)+6)/12
-- Twice the number of unordered pairs in a single class.
def B (n : Int) := n*(n-1)
theorem sq (x : Int) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have := Int.mul_nonneg (show 0 ≤ -x by omega) (show 0 ≤ -x by omega)
    rwa [Int.neg_mul_neg] at this

theorem identity (s p a b u v : Int) (h : a+b = s-p) (k : u+v = s-2*p) :
    6*(B a+B b-B u-B v) = (s-1)*(s-1) - (3*p-s+1)*(3*p-s+1) +
      3*((a-b)*(a-b)-(u-v)*(u-v)) := by
  rw [show b = s-p-a by omega, show v = s-2*p-u by omega]
  unfold B
  grind




def N (d : Test m) : Int := card d
theorem countEq (d : Test m) :
    N d = sumV (List.finRange m) (fun x => indicator (d x)) := (howMany d).symm

theorem splitN (d c : Test m) :
    N (fun x => d x && c x) + N (fun x => d x && !c x) = N d := by
  simp only [countEq, ← addSum]
  congr 1
  funext x
  cases d x <;> cases c x <;> decide

theorem removeN (d c : Test m) :
    N d - N c ≤ N (fun x => d x && !c x) := by
  have h := mono (List.finRange m) (fun x => indicator (d x && c x))
    (fun x => indicator (c x)) (by intro x; cases d x <;> cases c x <;> decide)
  rw [howMany,howMany] at h
  have := splitN d c
  unfold N at *
  omega

theorem compl (c : Test m) : N (fun x => !c x) = m - N c := by
  have := splitN (fun _ => true) c
  have all : N (m:=m) (fun _ => true) = m := by simp [N,card,List.filter_eq_self.mpr (show ∀ _ ∈ List.finRange m, true = true by simp)]
  rw [all] at this
  simp at this
  change N c + _ = _ at this
  omega

def duo (d : Test m) (x y : Fin m) := 2 * indicator (d x && d y)
def rows (l : List (Fin m)) (f : Fin m → Fin m → Int) : Int :=
  match l with
  | [] => 0
  | x::xs => sumV xs (f x) + rows xs f

theorem duoSum (d : Test m) : rows (List.finRange m) (duo d) = B (N d) := by
  rw [countEq]
  generalize List.finRange m = l
  induction l with
  | nil => rfl
  | cons x xs ih =>
    rw [rows,ih]
    change sumV xs (fun y => 2 * indicator (d x && d y)) + _ = B (indicator (d x) + sumV xs _)
    cases h : d x with
    | true =>
      simp only [Bool.true_and,mulSum,show indicator true = 1 by rfl,B]
      grind
    | false =>
      have z : sumV xs (fun _ => 2 * indicator false) = 0 := by
        clear ih
        induction xs <;> simp_all [sumV,indicator]
      simp only [Bool.false_and,z,Int.zero_add]
      rw [show indicator false = 0 by rfl,Int.zero_add]

theorem rowsAdd (l : List (Fin m)) (f g : Fin m → Fin m → Int) :
    rows l (fun x y => f x y + g x y) = rows l f + rows l g := by
  induction l with
  | nil => rfl
  | cons x xs ih => rw [rows,rows,rows,addSum,ih]; omega

-- Lift a pointwise inequality to the edge list, counting nonedges as zero.
-- Both sides also include pairs from two prescribed vertex classes.
theorem comparePairs (G : Graph m) (f : E m → Int) (a b u v : Test m)
    (h : ∀ x y, x ≠ y → (if G.adj x y then 2*f (x,y) else 0) + (duo u x y + duo v x y)
      ≤ duo a x y + duo b x y) :
    2*sumV (edges G) f + (B (N u)+B (N v)) ≤ B (N a)+B (N b) := by
  simp only [← duoSum, ← rowsAdd]
  unfold edges
  have nd := List.nodup_finRange m
  generalize List.finRange m = l at *
  induction l with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    obtain ⟨hx,hn⟩ := List.nodup_cons.mp nd
    specialize ih hn
    rw [pairs, rows, rows]
    have row : 2*sumV ((xs.filter (G.adj x)).map (fun y => (x,y))) f +
        sumV xs (fun y => duo u x y + duo v x y) ≤
        sumV xs (fun y => duo a x y + duo b x y) := by
      clear ih hn nd
      induction xs with
      | nil => exact Int.le_refl _
      | cons y ys iy =>
        simp at hx
        specialize iy hx.2
        have hh := h x y hx.1
        cases e : G.adj x y <;> simp [sumV,e] at hh iy ⊢ <;> omega
    simp only [sumV,List.map_append,List.sum_append] at *
    omega


theorem npos (d : Test m) : 0 ≤ N d := by unfold N; omega

theorem takeN (d : Test m) (n : Int) (hn : 0 ≤ n) (le : n ≤ N d) :
    ∃ c : Test m, N (fun x => d x && c x) = n := by
  unfold N card at le
  obtain ⟨c,h,sub⟩ := select d _ (List.nodup_finRange m) n.toNat (by omega)
  have eq : (fun x => d x && c x) = c := by
    funext x
    cases e : c x <;> simp [*]
  refine ⟨c,?_⟩
  rw [eq]
  unfold N card
  omega

def left (d c : Test m) := fun x => d x && c x
def right (d c : Test m) := fun x => d x && !c x
def both (d c : Test m) := B (N (left d c)) + B (N (right d c))

theorem sizes (d c : Test m) : N (left d c) + N (right d c) = N d := splitN d c

theorem squares (x y : Int) (a : -y ≤ x) (b : x ≤ y) : x*x ≤ y*y := by
  have h := Int.mul_nonneg (show 0 ≤ y-x by omega) (show 0 ≤ y+x by omega)
  have e : (y-x)*(y+x) = y*y-x*x := by grind
  omega

-- Keep the neutral colors. Clamp the ideal left positive count to [0,p].
-- The squared imbalance grows by at most one, including rounding.
theorem balanced (P Z C : Test m) (dis : ∀ x, P x = true → Z x = false) :
    ∃ c : Test m, (∀ x, Z x = true → c x = C x) ∧
      6*(both (fun x => P x || Z x) c - both Z c) ≤
        (2*N P+N Z-1)*(2*N P+N Z-1)+3 := by
  let p := N P
  let u := N (left Z C)
  let v := N (right Z C)
  let n := max 0 (min p ((p+v-u)/2))
  have hp : 0 ≤ p := npos P
  obtain ⟨d,hd⟩ := takeN P n (by unfold n; omega) (by change _ ≤ p; unfold n; omega)
  let c := fun x => if Z x then C x else d x
  let W := fun x => P x || Z x
  refine ⟨c,by intro x h; simp [c,h],?_⟩
  have l : left Z c = left Z C := by funext x; simp [left,c]; split <;> simp_all
  have r : right Z c = right Z C := by funext x; simp [right,c]; split <;> simp_all
  have add (a b : Test m) (h : ∀ x, indicator (a x) = indicator (b x) + indicator (Z x)) :
      N a = N b + N Z := by simp only [countEq,h,addSum]
  have w : N W = p + N Z := by
    apply add W P
    intro x
    specialize dis x
    unfold W
    cases hx : P x <;> cases hy : Z x <;> simp [hx,hy] at dis <;> decide
  have la : N (left W c) = n + u := by
    rw [← hd]
    unfold u
    simp only [countEq,← addSum]
    congr 1
    funext x
    specialize dis x
    unfold left W c
    cases hx : P x <;> cases hy : Z x <;> simp [hx,hy,indicator] at dis ⊢
  have uv : u + v = N Z := sizes Z C
  have rb : N (right W c) = p-n+v := by have := sizes W c; omega
  change 6*(both W c - both Z c) ≤ (2*p+N Z-1)*(2*p+N Z-1)+3
  unfold both
  rw [la,rb,l,r]
  have id := identity (2*p+N Z) p (n+u) (p-n+v) u v (by omega) (by omega)
  have loss := sq (3*p-(2*p+N Z)+1)
  have bound : (n+u-(p-n+v))*(n+u-(p-n+v)) ≤ (u-v)*(u-v)+1 := by
    let x := n+u-(p-n+v)
    change x*x ≤ _
    have tr : (-1 ≤ x ∧ x ≤ 1) ∨ (-(u-v) ≤ x ∧ x ≤ u-v) ∨
        (-(v-u) ≤ x ∧ x ≤ v-u) := by unfold x n; omega
    rcases tr with h|h|h
    · have := squares x 1 h.1 h.2
      have := sq (u-v)
      omega
    · have := squares x _ h.1 h.2; omega
    · have := squares x _ h.1 h.2
      have e : (v-u)*(v-u) = (u-v)*(u-v) := by grind
      omega
  change 6*(B (n+u)+B (p-n+v)-(B u+B v)) ≤ _
  omega


def same (d c : Test m) (x y : Fin m) := 2*indicator (d x && d y && (c x == c y))

theorem pairsBound (G : Graph m) (f : E m → Int) (a c u d : Test m)
    (h : ∀ x y, x ≠ y → (if G.adj x y then 2*f (x,y) else 0) + same u d x y
      ≤ same a c x y) :
    2*sumV (edges G) f + both u d ≤ both a c := by
  have eq (w k : Test m) (x y : Fin m) :
      duo (left w k) x y + duo (right w k) x y = same w k x y := by
    unfold duo left right same
    cases w x <;> cases w y <;> cases k x <;> cases k y <;> decide
  apply comparePairs
  simp only [eq]
  exact h

theorem diffSum {α} (l : List α) (f g : α → Int) :
    sumV l (fun x => f x - g x) = sumV l f - sumV l g := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp [sumV] at ih ⊢; omega

def pos (A : Attach m) (r : Test m) := fun x => !r x && deleted (A x)
def neutral (A : Attach m) (r : Test m) := fun x => !r x && (score (A x).val == 0)

theorem excess (G : Graph m) (o : Extras) (A : Attach m) (t : Nat)
    (h : delta G o A 3 = t ∨ delta G o A 3 = -(t : Int)) :
    ∃ r c, card r = t ∧ delta G o A 4 - cut G r c ≤ gap (m-t : Int) := by
  rw [triangles] at h
  obtain ⟨r,hr,hz⟩ := reserve A t h
  let P := pos A r
  let Z := neutral A r
  have dis (x) : P x = true → Z x = false := by simp [P,Z,pos,neutral,deleted]; omega
  have sz : 2*N P+N Z = (m:Int)-t := by
    have eq : (fun x => 2*indicator (P x) + indicator (Z x)) =
        fun x => indicator (!r x) + charge A r x := by
      funext x
      exact (show ∀ (a : Mask) (b : Bool),
        2*indicator (!b && deleted a) + indicator (!b && (score a.val == 0)) =
        indicator (!b) + (if b then 0 else score a.val) by decide +kernel) (A x) (r x)
    simp only [countEq,← mulSum,← addSum,eq]
    rw [addSum,hz,howMany]
    have hc := compl r
    unfold N at hc
    omega
  obtain ⟨c,hc,b⟩ := balanced P Z (color ∘ A) dis
  rw [sz] at b
  let W := fun x => P x || Z x
  have localI (x y : Fin m) (_ : x ≠ y) :
      (if G.adj x y then 2*(value A (x,y)-credit r c (x,y)) else 0) +
        same Z c x y ≤ same W c x y := by
    have sub : same Z c x y ≤ same W c x y := by
      unfold same W indicator
      split <;> split <;> simp_all only [Bool.and_eq_true,Bool.or_eq_true] <;> grind
    split
    · have lim : value A (x,y) ≤ 1 := bounded _ _
      by_cases hle : value A (x,y) ≤ credit r c (x,y)
      · omega
      have cr : credit r c (x,y) = 0 := by unfold credit indicator at hle ⊢; split <;> grind
      have one : edge (A x) (A y) = 1 := by change value A (x,y) = 1; omega
      have cr0 := cr
      simp [credit,indicator] at cr
      have act (i : Fin m) (a : r i = false) (k : score (A i).val ≠ -1) : W i = true := by
        have all : ∀ w : Mask, score w.val ≠ -1 → deleted w || (score w.val == 0) := by decide +kernel
        simpa [W,P,Z,pos,neutral,a] using all (A i) k
      obtain ⟨nx,ny⟩ := negLocal _ _ one
      have wx := act x cr.1.1 nx
      have wy := act y cr.1.2 ny
      have no : ¬ (Z x = true ∧ Z y = true) := by
        rintro ⟨zx,zy⟩
        have cx := hc x zx
        have cy := hc y zy
        simp [Function.comp] at cx cy
        have ne := necLocal _ _ one
        simp [Z,neutral] at zx zy
        simp [deleted,zx,zy] at ne
        grind
      have sw : same W c x y = 2 := by simp [same,wx,wy,cr.2,indicator]
      have zz : same Z c x y = 0 := by simp [same,indicator,no]
      omega
    · omega
  have q := pairsBound G (fun e => value A e - credit r c e) W c Z c localI
  rw [diffSum] at q
  refine ⟨r,c,hr,?_⟩
  rw [quartet]
  unfold cut gap
  unfold W at q
  omega


-- A clique joined to two independent parts, with isolates outside W.
def joinGraph (W Z C : Test m) : Graph m where
  adj x y := x != y && W x && W y && !(Z x && Z y && (C x == C y))
  symm x y := by apply Bool.eq_iff_iff.mpr; simp; grind
  loopless x := by simp

def labels (W Z C : Test m) : Attach m :=
  fun x => if W x then (if Z x then (if C x then 7 else 13) else 5) else 3

theorem witnessGain (G : Graph m) (o : Extras) (W Z C : Test m)
    (sub : ∀ x, Z x = true → W x = true) :
    delta G o (labels W Z C) 3 = N W - N Z - (m - N W) := by
  rw [triangles]
  have eq : (fun x => score (labels W Z C x).val) =
      fun x => indicator (W x) - indicator (Z x) - indicator (!W x) := by
    funext x
    specialize sub x
    unfold labels
    cases hw : W x <;> cases hz : Z x <;> cases C x <;> simp [hw,hz] at sub <;> decide
  unfold gain
  rw [eq,diffSum,diffSum,howMany,howMany,howMany,← compl]
  rfl

theorem witnessBound (W Z C r c : Test m) (o : Extras) :
    both (right W r) c - both Z C ≤
      2*(delta (joinGraph W Z C) o (labels W Z C) 4 - cut (joinGraph W Z C) r c) := by
  let A := labels W Z C
  let G := joinGraph W Z C
  have localI (x y : Fin m) (ne : x ≠ y) :
      (if G.adj x y then 2*(credit r c (x,y)-value A (x,y)) else 0) +
        same (right W r) c x y ≤ same Z C x y := by
    have nz : 0 ≤ same Z C x y := by unfold same indicator; split <;> decide
    by_cases ad : G.adj x y = true
    · simp only [ad,ite_true]
      simp [G,joinGraph] at ad
      have one : value A (x,y) = 1 := by
        simp only [value,A,labels,ad.1.1.2,ad.1.2,ite_true]
        cases a : Z x <;> cases b : Z y <;> cases d : C x <;> cases e : C y <;>
          simp [a,b,d,e] at ad <;> decide
      rw [one]
      unfold credit same right indicator
      simp only
      split <;> split <;> split <;> simp_all only [Bool.and_eq_true,Bool.or_eq_true,
        Bool.not_eq_true',beq_iff_eq,bne_iff_ne] <;> grind
    · simp only [ad]
      simp [G,joinGraph,ne] at ad
      unfold same right indicator
      split <;> split <;> simp_all only [Bool.and_eq_true,beq_iff_eq] <;> grind
  have q := pairsBound G (fun e => credit r c e - value A e) Z C (right W r) c localI
  rw [diffSum] at q
  rw [quartet]
  change _ ≤ 2*(sumV (edges G) (value A) - sumV (edges G) (credit r c))
  omega

-- Extra surviving vertices can only help once s − p ≥ 1. At s = 0
-- the quadratic product can be −1, so handle that endpoint separately.
-- The final slack of ten disappears when comparing multiples of twelve.
theorem sharpArithmetic (s p a b u v : Int) (hs : 0 ≤ s) (hp : p = s/3)
    (h : s-p ≤ a+b) (k : u+v = s-2*p) (bal : u = (s-2*p)/2) :
    12*gap s ≤ 6*(B a+B b-(B u+B v)) + 10 := by
  have d1 := squares (3*p-s+1) 1 (by omega) (by omega)
  have d2 := squares (u-v) 1 (by omega) (by omega)
  have d3 := sq (a-b)
  have prod : -1 ≤ (a+b-(s-p))*(a+b+(s-p)-2) := by
    by_cases h1 : 2 ≤ a+b+(s-p)
    · have := Int.mul_nonneg (show 0 ≤ a+b-(s-p) by omega)
        (show 0 ≤ a+b+(s-p)-2 by omega)
      omega
    · have e : s-p = 0 := by omega
      have d := sq (a+b-1)
      rw [e]
      grind
  have eq : 6*(B a+B b-(B u+B v)) = (s-1)*(s-1) - (3*p-s+1)*(3*p-s+1) +
      3*((a-b)*(a-b)-(u-v)*(u-v)) + 3*((a+b-(s-p))*(a+b+(s-p)-2)) := by
    rw [show v = s-2*p-u by omega]
    unfold B
    grind
  unfold gap
  by_cases z : s = 0
  · subst s
    omega
  · have non := Int.mul_nonneg (show 0 ≤ a+b-(s-p) by omega)
      (show 0 ≤ a+b+(s-p)-2 by omega)
    omega


theorem sharp (m t : Nat) (ht : t ≤ m) (o : Extras) :
    ∃ (G : Graph m) (A : Attach m), delta G o A 3 = t ∧
      ∀ r c, card r = t → gap (m-t : Int) ≤ delta G o A 4 - cut G r c := by
  let s := (m:Int)-t
  let p := s/3
  have hs : 0 ≤ s := by unfold s; omega
  have hp : p = s/3 := rfl
  have all : N (m:=m) (fun _ => true) = m := by
    simp [N,card,List.filter_eq_self.mpr (show ∀ _ ∈ List.finRange m, true = true by simp)]
  obtain ⟨w,hw⟩ := takeN (m:=m) (fun _ => true) (m-p) (by unfold s at *; omega) (by omega)
  let W := left (m:=m) (fun _ => true) w
  change N W = m-p at hw
  obtain ⟨z,hz⟩ := takeN W (s-2*p) (by omega) (by unfold s at *; omega)
  let Z := left W z
  change N Z = s-2*p at hz
  obtain ⟨C,hc⟩ := takeN Z ((s-2*p)/2) (by omega) (by omega)
  refine ⟨joinGraph W Z C, labels W Z C, ?_, ?_⟩
  · rw [witnessGain _ _ _ _ _ (by intro x; simp [Z,left]; grind)]
    unfold s at *
    omega
  · intro r c hr
    have rem : s-p ≤ N (right W r) := by
      have q : N W - N r ≤ N (right W r) := removeN W r
      have nr : N r = t := by simp [N,hr]
      unfold s at *
      omega
    have h := sharpArithmetic s p _ _ _ _ hs hp
      (show _ ≤ N (left (right W r) c) + N (right (right W r) c) by rw [sizes]; exact rem) ((sizes Z C).trans hz) hc
    have b := witnessBound W Z C r c o
    unfold both at b
    change gap s ≤ _
    omega

-- Both inner objectives are attained on the same exterior G.
def GapValue (m t : Nat) (o : Extras) (absolute : Bool) (g : Int) :=
  ∃ (G : Graph m) (f v : Int), Greatest (CutValue G t) f ∧
    Greatest (if absolute then AbsValue G o t else GainValue G o t) v ∧ g = v-f

theorem bound (G : Graph m) (o : Extras) (t : Nat) (f : Int)
    (hf : Greatest (CutValue G t) f) (A : Attach m) (h : (delta G o A 3).natAbs = t) :
    ((delta G o A 4).natAbs : Int) - f ≤ gap (m-t : Int) := by
  by_cases sign : 0 ≤ delta G o A 4
  · obtain ⟨r,c,hr,hc⟩ := excess G o A t (by omega)
    have := hf.2 _ ⟨r,c,hr,rfl⟩
    omega
  · obtain ⟨a,b⟩ := reverse G o A
    obtain ⟨r,c,hr,hc⟩ := excess G o (flip ∘ A) t (by omega)
    have := hf.2 _ ⟨r,c,hr,rfl⟩
    omega

/-- Sharp maximum over all exteriors, in either objective. -/
theorem theorem2 (m t : Nat) (ht : t ≤ m) (o : Extras) (absolute : Bool) :
    Greatest (GapValue m t o absolute) (gap (m-t : Int)) := by
  have ub : ∀ g, GapValue m t o absolute g → g ≤ gap (m-t : Int) := by
    rintro g ⟨G,f,v,hf,hv,rfl⟩
    cases absolute
    · obtain ⟨A,ha,rfl⟩ := (show GainValue G o t v from hv.1)
      have := bound G o t f hf A (by omega)
      omega
    · obtain ⟨A,ha,rfl⟩ := (show AbsValue G o t v from hv.1)
      exact bound G o t f hf A ha
  refine ⟨?_,ub⟩
  obtain ⟨G,A,ha,lower⟩ := sharp m t ht o
  obtain ⟨f,v,a,hf,hv,hab,_,_⟩ := unrestricted G o t ht
  obtain ⟨r,c,hr,he⟩ := hf.1
  specialize lower r c hr
  cases absolute
  · have := ub (v-f) ⟨G,f,v,hf,hv,rfl⟩
    have := hv.2 _ ⟨A,ha,rfl⟩
    exact ⟨G,f,v,hf,hv,by omega⟩
  · have := ub (a-f) ⟨G,f,a,hf,hab,rfl⟩
    have := hab.2 _ ⟨A,by omega,rfl⟩
    exact ⟨G,f,a,hf,hab,by omega⟩

#print axioms theorem2
end Switch.T2
