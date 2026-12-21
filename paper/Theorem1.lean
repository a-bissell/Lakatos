import Theorem3

namespace Switch.T1
open T3
set_option maxHeartbeats 2000000
variable {m : Nat}
abbrev E (m : Nat) := Fin m × Fin m

def indicator (b : Bool) : Int := if b then 1 else 0

theorem addSum {α} (l : List α) (f g : α → Int) :
    sumV l (fun x => f x + g x) = sumV l f + sumV l g := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp [sumV] at ih ⊢; omega

theorem mulSum {α} (l : List α) (r : Int) (f : α → Int) :
    sumV l (fun x => r * f x) = r * sumV l f := by
  induction l with
  | nil => simp [sumV]
  | cons x xs ih => simp [sumV, Int.mul_add] at ih ⊢; omega

theorem mono {α} (l : List α) (f g : α → Int) (h : ∀ x, f x ≤ g x) :
    sumV l f ≤ sumV l g := by
  induction l with
  | nil => exact Int.le_refl _
  | cons x xs ih => exact Int.add_le_add (h x) ih

theorem howMany (d : Test m) :
    sumV (List.finRange m) (fun x => indicator (d x)) = card d := by
  unfold card sumV
  generalize List.finRange m = l
  induction l with
  | nil => simp
  | cons x xs ih => cases h : d x <;> simp [indicator, h] at ih ⊢ <;> omega

-- Degree counts incident endpoints, with each edge listed once.
def hits (x : Fin m) (e : E m) : Int :=
  indicator (x == e.1) + indicator (x == e.2)
def degree (G : Graph m) (x : Fin m) := sumV (edges G) (hits x)
def Regular (G : Graph m) := ∃ d, ∀ x, degree G x = d

theorem swapSum {α β} (l : List α) (s : List β) (f : α → β → Int) :
    sumV l (fun x => sumV s (f x)) = sumV s (fun y => sumV l (fun x => f x y)) := by
  induction l with
  | nil =>
    change (0:Int) = sumV s (fun _ => 0)
    induction s with
    | nil => rfl
    | cons b bs ih => simpa [sumV] using ih
  | cons a l ih =>
    change sumV s (f a) + sumV l _ = sumV s (fun y => f a y + sumV l (fun x => f x y))
    rw [ih, addSum]

theorem single (f : Fin m → Int) (v : Fin m) :
    sumV (List.finRange m) (fun x => indicator (x == v) * f x) = f v := by
  have aux (l : List (Fin m)) (nd : l.Nodup) :
      sumV l (fun x => indicator (x == v) * f x) = if v ∈ l then f v else 0 := by
    induction l with
    | nil => simp [sumV]
    | cons x xs ih =>
      obtain ⟨h,hn⟩ := List.nodup_cons.mp nd
      specialize ih hn
      by_cases eq : x = v
      · subst x; simp [sumV, indicator, h] at ih ⊢; omega
      · simp [sumV, indicator, eq, Ne.symm eq] at ih ⊢; exact ih
  simpa [List.mem_finRange] using aux _ (List.nodup_finRange m)

theorem handshake (G : Graph m) (f : Fin m → Int) :
    sumV (edges G) (fun e => f e.1 + f e.2) =
    sumV (List.finRange m) (fun x => degree G x * f x) := by
  have aux (x : Fin m) : degree G x * f x =
      sumV (edges G) (fun e => hits x e * f x) := by
    simp only [Int.mul_comm _ (f x), mulSum, degree]
  simp only [aux]
  rw [swapSum (List.finRange m) (edges G) (fun x e => hits x e * f x)]
  simp only [hits, Int.add_mul, addSum, single]

-- Select exactly n vertices of any sufficiently large color class.
theorem select (p : Test m) (l : List (Fin m)) (nd : l.Nodup)
    (n : Nat) (hn : n ≤ (l.filter p).length) :
    ∃ r : Test m, (l.filter r).length = n ∧ ∀ x, r x = true → p x = true := by
  induction l generalizing n with
  | nil =>
    simp at hn
    exact ⟨fun _ => false, by simp [hn], by simp⟩
  | cons x xs ih =>
    obtain ⟨hx,hxs⟩ := List.nodup_cons.mp nd
    cases n with
    | zero => exact ⟨fun _ => false, by simp, by simp⟩
    | succ n =>
      cases hp : p x with
      | false =>
        obtain ⟨r,hr,sub⟩ := ih hxs (n+1) (by simpa [hp] using hn)
        have no : r x = false := Bool.eq_false_iff.mpr fun h => by simpa [hp] using sub x h
        exact ⟨r,by simp [no,hr],sub⟩
      | true =>
        obtain ⟨r,hr,sub⟩ := ih hxs n (by simpa [hp] using hn)
        let u := fun y => (y == x) || r y
        have same : xs.filter u = xs.filter r := by
          apply List.filter_congr
          intro y hy
          have ne : y ≠ x := fun e => hx (e ▸ hy)
          simp [u,ne]
        refine ⟨u, ?_, ?_⟩
        · have yes : u x = true := by simp [u]
          simp [yes,same,hr]
        · intro y hy
          by_cases e : y = x
          · exact e.symm ▸ hp
          · exact sub y (by simpa [u,e] using hy)

def charge (A : Attach m) (r : Test m) (x : Fin m) :=
  if r x then (0:Int) else score (A x).val

theorem reserve (A : Attach m) (t : Nat) (h : gain A = t ∨ gain A = -(t : Int)) :
    ∃ r : Test m, card r = t ∧ sumV (List.finRange m) (charge A r) = 0 := by
  let s : Int := if gain A = t then 1 else -1
  have hs : s = 1 ∨ s = -1 := by unfold s; split <;> simp
  have ht : gain A = s*t := by unfold s; split <;> simp_all
  let p := fun x => score (A x).val == s
  have aux (x : Fin m) : s * score (A x).val ≤ indicator (p x) := by
    have a := (show ∀ v : Mask, -1 ≤ score v.val ∧ score v.val ≤ 1 by decide +kernel) (A x)
    rcases hs with e|e <;> simp [p,indicator,e] <;> split <;> omega
  have bound := mono (List.finRange m) _ _ aux
  rw [mulSum, howMany] at bound
  change s * gain A ≤ _ at bound
  rw [ht] at bound
  have le : t ≤ card p := by rcases hs with e|e <;> simp [e] at bound <;> omega
  obtain ⟨r,hr,sub⟩ := select p _ (List.nodup_finRange m) t le
  have eq : (fun x => score (A x).val) =
      fun x => charge A r x + s * indicator (r x) := by
    funext x
    cases e : r x with
    | false => simp [charge,indicator,e]
    | true =>
      have he := sub x e
      simpa [p,charge,indicator,e] using he
  unfold gain at ht
  rw [eq,addSum,mulSum,howMany,show card r = t from hr] at ht
  exact ⟨r,hr,by omega⟩

def credit (r c : Test m) (e : E m) : Int :=
  indicator (r e.1 || r e.2 || c e.1 != c e.2)

def cut (G : Graph m) (r c : Test m) := sumV (edges G) (credit r c)
def paintCut (r c : Test m) (x : Fin m) : Mask :=
  if r x then 5 else if c x then 7 else 13

theorem quartet (G : Graph m) (o : Extras) (A : Attach m) :
    delta G o A 4 = sumV (edges G) (value A) := by rw [actual, four]; rfl

theorem lower (G : Graph m) (o : Extras) (r c : Test m) :
    delta G o (paintCut r c) 3 = card r ∧ delta G o (paintCut r c) 4 = cut G r c := by
  rw [triangles, quartet]
  have eq : (fun x => score (paintCut r c x).val) = fun x => indicator (r x) := by
    funext x
    unfold paintCut
    cases r x <;> cases c x <;> decide
  have e2 : value (paintCut r c) = credit r c := by
    funext e
    unfold value credit paintCut
    cases r e.1 <;> cases r e.2 <;> cases c e.1 <;> cases c e.2 <;> decide
  unfold gain cut
  rw [eq,howMany,e2]
  exact ⟨rfl,rfl⟩

def side (A : Attach m) (i : Nat) : Test m := fun x => (code (A x)).testBit i

theorem localBound (A : Attach m) (r : Test m) (e : E m) :
    2 * value A e ≤ credit r (side A 0) e + credit r (side A 1) e +
      (charge A r e.1 + charge A r e.2) := by
  have h := twoCuts (A e.1) (A e.2) (r e.1) (r e.2)
  unfold value credit side charge indicator
  unfold dist at h
  cases a : r e.1 <;> cases b : r e.2 <;> simp [a,b] at h ⊢
  all_goals simpa only [Int.add_assoc] using h

theorem upper (G : Graph m) (o : Extras) (reg : Regular G) (A : Attach m) (t : Nat)
    (h : delta G o A 3 = t ∨ delta G o A 3 = -(t : Int)) :
    ∃ r c, card r = t ∧ delta G o A 4 ≤ cut G r c := by
  rw [triangles] at h
  obtain ⟨r,hr,hz⟩ := reserve A t h
  obtain ⟨d,hd⟩ := reg
  have bound := mono (edges G) _ _ (localBound A r)
  rw [mulSum,addSum,addSum,handshake] at bound
  simp only [hd,mulSum,hz,Int.mul_zero,Int.add_zero] at bound
  rw [quartet]
  unfold cut
  by_cases ok : sumV (edges G) (value A) ≤ sumV (edges G) (credit r (side A 0))
  · exact ⟨r,side A 0,hr,ok⟩
  · exact ⟨r,side A 1,hr,by omega⟩

-- Exchange terminals 1 and 2, leaving both optional edges invariant.
def flip (x : Mask) : Mask :=
  ⟨((x.val &&& 9) + 2 * (x.val / 4 % 2) + 4 * (x.val / 2 % 2)) % 16,
   Nat.mod_lt _ (by decide)⟩

theorem reverse (G : Graph m) (o : Extras) (A : Attach m) :
    delta G o (flip ∘ A) 3 = -delta G o A 3 ∧
    delta G o (flip ∘ A) 4 = -delta G o A 4 := by
  have a : ∀ x : Mask, score (flip x).val = -1 * score x.val := by decide +kernel
  have b : ∀ x y : Mask, edge (flip x) (flip y) = -1 * edge x y := by decide +kernel
  rw [triangles, triangles, quartet, quartet]
  have eq : value (flip ∘ A) = fun e => -1 * value A e :=
    funext fun e => b (A e.1) (A e.2)
  unfold gain
  simp only [eq, Function.comp_apply, a, mulSum]
  simp

theorem upperAbs (G : Graph m) (o : Extras) (reg : Regular G) (A : Attach m)
    (t : Nat) (h : (delta G o A 3).natAbs = t) :
    ∃ r c, card r = t ∧ ((delta G o A 4).natAbs : Int) ≤ cut G r c := by
  by_cases sign : 0 ≤ delta G o A 4
  · obtain ⟨r,c,hr,hc⟩ := upper G o reg A t (by omega)
    exact ⟨r,c,hr,by omega⟩
  · obtain ⟨a,b⟩ := reverse G o A
    obtain ⟨r,c,hr,hc⟩ := upper G o reg (flip ∘ A) t (by omega)
    exact ⟨r,c,hr,by omega⟩

-- A maximum means both an attainable value and an upper bound.
def Greatest (P : Int → Prop) (v : Int) := P v ∧ ∀ w, P w → w ≤ v

def CutValue (G : Graph m) (t : Nat) (v : Int) :=
  ∃ r c, card r = t ∧ cut G r c = v

def GainValue (G : Graph m) (o : Extras) (t : Nat) (v : Int) :=
  ∃ A, delta G o A 3 = t ∧ delta G o A 4 = v

def AbsValue (G : Graph m) (o : Extras) (t : Nat) (v : Int) :=
  ∃ A, (delta G o A 3).natAbs = t ∧ ((delta G o A 4).natAbs : Int) = v

theorem cutBounds (G : Graph m) (r c : Test m) :
    0 ≤ cut G r c ∧ cut G r c ≤ (edges G).length := by
  unfold cut sumV
  generalize edges G = l
  induction l with
  | nil => simp
  | cons e es ih =>
    have hp : 0 ≤ credit r c e ∧ credit r c e ≤ 1 := by
      unfold credit indicator; split <;> decide
    simp only [List.map_cons, List.sum_cons, List.length_cons, Int.natCast_add, Int.natCast_one]
    omega

theorem attainAbove {P : Int → Prop} {a n : Int}
    (ha : P a) (cap : ∀ v, P v → v ≤ n) : ∃ b, Greatest P b ∧ a ≤ b := by
  let Loss := fun k : Nat => P (n - k)
  have seed := cap a ha
  obtain ⟨k,hk,least⟩ := minimum (P:=Loss) ⟨(n-a).toNat, by
    unfold Loss
    rwa [show n - ((n-a).toNat : Int) = a by omega]⟩
  have best : Greatest P (n-k) := by
    refine ⟨hk,?_⟩
    intro v hv
    have bound := cap _ hv
    have le := least (n-v).toNat (by unfold Loss; rwa [show n - ((n-v).toNat : Int) = v by omega])
    omega
  exact ⟨_,best,best.2 a ha⟩

theorem bestCut (G : Graph m) (t : Nat) (ht : t ≤ m) :
    ∃ v, Greatest (CutValue G t) v := by
  obtain ⟨r,hr,_⟩ := select (fun _ => true) _ (List.nodup_finRange m) t (by rw [List.filter_eq_self.mpr (by simp), List.length_finRange]; exact ht)
  let c : Test m := fun _ => false
  let n : Int := (edges G).length
  have cap : ∀ v, CutValue G t v → v ≤ n := by
    rintro _ ⟨u,w,_,rfl⟩
    exact (cutBounds G u w).2
  have init : CutValue G t (cut G r c) := ⟨r,c,hr,rfl⟩
  obtain ⟨v,hv,_⟩ := attainAbove init cap
  exact ⟨v,hv⟩

theorem realize (G : Graph m) (o : Extras) (t : Nat) (v : Int)
    (hv : CutValue G t v) : GainValue G o t v ∧ AbsValue G o t v := by
  obtain ⟨r,c,hr,rfl⟩ := hv
  obtain ⟨a,b⟩ := lower G o r c
  have h := (cutBounds G r c).1
  exact ⟨⟨_,a.trans (by rw [hr]),b⟩, ⟨paintCut r c,by omega,by omega⟩⟩

theorem correspondence (G : Graph m) (o : Extras) (reg : Regular G)
    (t : Nat) (v : Int) (hv : Greatest (CutValue G t) v) :
    Greatest (GainValue G o t) v ∧ Greatest (AbsValue G o t) v := by
  obtain ⟨a,b⟩ := realize G o t v hv.1
  refine ⟨⟨a,?_⟩,⟨b,?_⟩⟩
  · rintro _ ⟨A,ha,rfl⟩
    obtain ⟨r,c,hr,le⟩ := upper G o reg A t (.inl ha)
    exact Int.le_trans le (hv.2 _ ⟨r,c,hr,rfl⟩)
  · rintro _ ⟨A,ha,rfl⟩
    obtain ⟨r,c,hr,le⟩ := upperAbs G o reg A t ha
    exact Int.le_trans le (hv.2 _ ⟨r,c,hr,rfl⟩)

/-- The same attained optimum for all three problems on regular exteriors. -/
theorem theorem1 (G : Graph m) (o : Extras) (t : Nat) (ht : t ≤ m) (reg : Regular G) :
    ∃ v, Greatest (CutValue G t) v ∧ Greatest (GainValue G o t) v ∧
      Greatest (AbsValue G o t) v := by
  obtain ⟨v,hv⟩ := bestCut G t ht
  exact ⟨v,hv,correspondence G o reg t v hv⟩
#print axioms theorem1

-- Ordinary MaxCut (no exemptions).
def crossing (c : Test m) (e : E m) : Int := indicator (c e.1 != c e.2)
def CutSize (G : Graph m) (v : Int) :=
  ∃ c, sumV (edges G) (crossing c) = v

theorem zeroBudget (G : Graph m) : CutValue G 0 = CutSize G := by
  funext v
  apply propext
  constructor
  · rintro ⟨r,c,h,rfl⟩
    have no : ∀ x, r x = false := by
      intro x
      apply Bool.eq_false_iff.mpr
      intro yes
      have mem := List.mem_filter.mpr ⟨List.mem_finRange x,yes⟩
      have empty : (List.finRange m).filter r = [] := List.length_eq_zero_iff.mp h
      simp [empty] at mem
    refine ⟨c,?_⟩
    have eq : credit r c = crossing c := by funext e; simp [credit,crossing,no]
    rw [cut, eq]
  · rintro ⟨c,rfl⟩
    exact ⟨fun _ => false,c,by simp [card],rfl⟩

theorem maxCut (G : Graph m) (o : Extras) (reg : Regular G) :
    ∃ v, Greatest (CutSize G) v ∧ Greatest (GainValue G o 0) v ∧
      Greatest (AbsValue G o 0) v := by
  rw [← zeroBudget]
  exact theorem1 G o 0 (Nat.zero_le _) reg

#print axioms maxCut

-- Identify incidence degree with the number of distinct neighbors.
theorem headHits (G : Graph m) (x u : Fin m) (xs : List (Fin m)) (nd : xs.Nodup) :
    sumV ((xs.filter (G.adj u)).map (fun y => (u,y))) (hits x) =
      (if x = u then ((xs.filter (G.adj u)).length : Int) else 0) +
      (if x ∈ xs then indicator (G.adj u x) else 0) := by
  induction xs with
  | nil => simp [sumV]
  | cons v vs ih =>
    obtain ⟨ne,hn⟩ := List.nodup_cons.mp nd
    specialize ih hn
    by_cases b : x = u
    · subst u
      by_cases h : x = v
      · subst v; simp [sumV,ne,G.loopless] at ih ⊢; exact ih
      · cases a : G.adj x v <;>
          simp [sumV, hits, indicator, h, a] at ih ⊢ <;> omega
    · by_cases h : x = v
      · subst v
        cases a : G.adj u x <;> simp [sumV, hits, indicator, ne, a, b] at ih ⊢ <;> omega
      · cases a : G.adj u v <;> simp [sumV, hits, indicator, h, a, b] at ih ⊢ <;> omega

theorem degree_eq (G : Graph m) (x : Fin m) : degree G x = card (G.adj x) := by
  have aux (l : List (Fin m)) (nd : l.Nodup) :
      sumV (pairs G l) (hits x) =
        if x ∈ l then ((l.filter (G.adj x)).length : Int) else 0 := by
    induction l with
    | nil => simp [sumV,pairs]
    | cons u us ih =>
      obtain ⟨ne,hn⟩ := List.nodup_cons.mp nd
      have append (a b : List (E m)) :
          sumV (a++b) (hits x) = sumV a (hits x) + sumV b (hits x) := by
        simp [sumV]
      rw [pairs,append,headHits G x u us hn,ih hn]
      by_cases eq : x = u
      · subst u; simp [ne,G.loopless]
      · rw [G.symm u x]
        cases a : G.adj x u <;> by_cases e : x ∈ us <;>
          simp [a,indicator,eq,e] <;> omega
  simpa [degree,edges,card,List.mem_finRange] using aux _ (List.nodup_finRange m)

theorem limit (G : Graph m) (o : Extras) (A : Attach m) :
    delta G o A 4 ≤ (edges G).length := by
  rw [quartet]
  generalize edges G = es
  induction es with
  | nil => simp [sumV]
  | cons e es ih =>
    have bound : value A e ≤ 1 := bounded _ _
    simp [sumV] at ih ⊢
    omega

/-- Both switch optima exist and dominate the exempted cut, for every graph. -/
theorem unrestricted (G : Graph m) (o : Extras) (t : Nat) (ht : t ≤ m) :
    ∃ f s a, Greatest (CutValue G t) f ∧ Greatest (GainValue G o t) s ∧
      Greatest (AbsValue G o t) a ∧ f ≤ s ∧ f ≤ a := by
  obtain ⟨f,hf⟩ := bestCut G t ht
  obtain ⟨hs,ha⟩ := realize G o t f hf.1
  have sb : ∀ v, GainValue G o t v → v ≤ ((edges G).length : Int) := by
    rintro _ ⟨A,_,rfl⟩
    exact limit G o A
  have ab : ∀ v, AbsValue G o t v → v ≤ ((edges G).length : Int) := by
    rintro _ ⟨A,_,rfl⟩
    have b := limit G o A
    have c := limit G o (flip ∘ A)
    rw [(reverse G o A).2] at c
    omega
  obtain ⟨s,ms,ls⟩ := attainAbove hs sb
  obtain ⟨a,ma,la⟩ := attainAbove ha ab
  exact ⟨f,s,a,hf,ms,ma,ls,la⟩

/-- Rephrase the equality using adjacency degree directly. -/
theorem regularMaxima (G : Graph m) (o : Extras) (t : Nat) (ht : t ≤ m)
    (reg : ∃ d, ∀ x, card (G.adj x) = d) :
    ∃ v, Greatest (CutValue G t) v ∧ Greatest (GainValue G o t) v ∧
      Greatest (AbsValue G o t) v := by
  obtain ⟨d,hd⟩ := reg
  exact theorem1 G o t ht ⟨d, fun x => by rw [degree_eq,hd]⟩

#print axioms unrestricted
#print axioms regularMaxima
end Switch.T1
