import Switch
namespace Switch
namespace T3
set_option maxHeartbeats 4000000
set_option maxRecDepth 5000
variable {m : Nat}

structure Graph (m : Nat) where
  adj : Fin m → Fin m → Bool
  symm : ∀ u v, adj u v = adj v u
  loopless : ∀ u, adj u u = false

abbrev Terminal := Fin 4
abbrev Vertex (m : Nat) := Sum Terminal (Fin m)
abbrev Attach (m : Nat) := Fin m → Mask
abbrev Extras := Bool × Bool

def terminal (o : Extras) (after : Bool) (a b : Terminal) : Bool :=
  match a.val, b.val with
  | 0, 1 | 1, 0 | 2, 3 | 3, 2 => !after
  | 0, 2 | 2, 0 | 1, 3 | 3, 1 => after
  | 0, 3 | 3, 0 => o.1
  | 1, 2 | 2, 1 => o.2
  | _, _ => false

def full (G : Graph m) (o : Extras) (A : Attach m) (b : Bool) :
    Vertex m → Vertex m → Bool
  | .inl i, .inl j => terminal o b i j
  | .inr u, .inr v => G.adj u v
  | .inl i, .inr v | .inr v, .inl i => (A v).val.testBit i.val

-- Count complete subsets by excluding or including the first vertex.
-- Inclusion restricts all later choices to its neighbors.
def count {V : Type} (adj : V → V → Bool) (p : V → Bool) (k : Nat) :
    List V → Int
  | [] => if k = 0 then 1 else 0
  | x :: xs => count adj p k xs +
      if p x && k != 0 then count adj (fun y => p y && adj x y) (k-1) xs else 0

def vertices (m : Nat) : List (Vertex m) :=
  (List.finRange m).map Sum.inr ++ [Sum.inl 0, Sum.inl 1, Sum.inl 2, Sum.inl 3]

def cliques (G : Graph m) (o : Extras) (A : Attach m) (b : Bool) (k : Nat) :=
  count (full G o A b) (fun _ => true) k (vertices m)

def delta (G : Graph m) (o : Extras) (A : Attach m) (k : Nat) :=
  cliques G o A true k - cliques G o A false k

def bit (x : Mask) (i : Terminal) := x.val.testBit i.val
def cap (x y : Mask) : Mask := ⟨x.val &&& y.val, Nat.lt_of_le_of_lt Nat.and_le_left x.isLt⟩

def elig (p : Fin m → Bool) (w : Mask) : Vertex m → Bool
  | .inl i => bit w i
  | .inr x => p x

def diff (G : Graph m) (o : Extras) (A : Attach m)
    (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) (k : Nat) :=
  let vs : List (Vertex m) := xs.map Sum.inr ++ [.inl 0, .inl 1, .inl 2, .inl 3]
  count (full G o A true) (elig p w) k vs -
    count (full G o A false) (elig p w) k vs

variable (G : Graph m) (o : Extras) (A : Attach m)
theorem step (x : Fin m) (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) (k : Nat) :
    diff G o A (x::xs) p w (k+1) = diff G o A xs p w (k+1) +
      if p x then diff G o A xs (fun y => p y && G.adj x y) (cap w (A x)) k else 0 := by
  have aux (b : Bool) : (fun y => elig p w y && full G o A b (.inr x) y) =
      elig (fun y => p y && G.adj x y) (cap w (A x)) := by
    funext y
    cases y <;> simp [elig, bit, full, cap, Nat.testBit_and]
  simp [diff, count, aux, show elig p w (.inr x) = p x from rfl]
  split <;> omega

theorem terminals : ∀ a b : Bool, ∀ w : Mask, ∀ k : Fin 5,
    count (terminal (a,b) true) (bit w) k.val [0,1,2,3] -
      count (terminal (a,b) false) (bit w) k.val [0,1,2,3] =
        if k.val = 2 then score w.val else 0 := by decide +kernel

theorem base (p : Fin m → Bool) (w : Mask) (k : Nat) (hk : k < 5) :
    diff G o A [] p w k = if k = 2 then score w.val else 0 := by
  have tr := terminals o.1 o.2 w ⟨k,hk⟩
  simp only [diff, List.map_nil, List.nil_append, count, elig, full] at *
  exact tr

theorem zero (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) :
    diff G o A xs p w 0 = 0 := by
  induction xs with
  | nil => exact base G o A p w 0 (by decide)
  | cons x xs ih => simpa [diff, count] using ih

theorem one (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) :
    diff G o A xs p w 1 = 0 := by
  induction xs with
  | nil => exact base G o A p w 1 (by decide)
  | cons x xs ih => simp [step G o A x xs p w 0, zero, ih]

theorem two (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) :
    diff G o A xs p w 2 = score w.val := by
  induction xs with
  | nil => exact base G o A p w 2 (by decide)
  | cons x xs ih => simp [step G o A x xs p w 1, one, ih]


def sumV {α : Type} (xs : List α) (f : α → Int) : Int := (xs.map f).sum

theorem three (xs : List (Fin m)) (p : Fin m → Bool) (w : Mask) :
    diff G o A xs p w 3 =
    sumV xs (fun v => if p v then edge w (A v) else 0) := by
  induction xs with
  | nil => exact base G o A p w 3 (by decide)
  | cons x xs ih =>
    rw [step G o A x xs p w 2, two, ih]
    simp [sumV, cap, edge, Int.add_comm]

def pairs (G : Graph m) : List (Fin m) → List (Fin m × Fin m)
  | [] => []
  | x::xs => ((xs.filter (G.adj x)).map (fun y => (x,y))) ++ pairs G xs

def edges (G : Graph m) := pairs G (List.finRange m)

def value (A : Attach m) (e : Fin m × Fin m) := edge (A e.1) (A e.2)

theorem incident (xs : List (Fin m)) (x : Fin m) :
    sumV xs (fun y => if G.adj x y then edge (A x) (A y) else 0) =
    sumV ((xs.filter (G.adj x)).map (fun y => (x,y))) (value A) := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    cases h : G.adj x y <;> simp [sumV, h, value] at ih ⊢ <;> omega

theorem cap_all : ∀ x : Mask, cap 15 x = x := by decide +kernel

theorem four (xs : List (Fin m)) :
    diff G o A xs (fun _ => true) 15 4 = sumV (pairs G xs) (value A) := by
  induction xs with
  | nil => exact base G o A (fun _ => true) 15 4 (by decide)
  | cons x xs ih =>
    rw [step G o A x xs (fun _ => true) 15 3, ih, cap_all, three]
    simp only [Bool.true_and, ite_true, incident, pairs]
    simp [sumV, Int.add_comm]

theorem actual (k : Nat) : delta G o A k =
    diff G o A (List.finRange m) (fun _ => true) 15 k := by
  have eq : elig (m:=m) (fun _ => true) 15 = fun _ => true := by
    funext v
    cases v with
    | inl i => exact (show ∀ j : Terminal, bit 15 j = true by decide) i
    | inr _ => rfl
  simp [diff, eq, delta, cliques, vertices]

def gain (A : Attach m) := sumV (List.finRange m) (fun v => score (A v).val)

theorem triangles : delta G o A 3 = gain A := by
  have eq : ∀ x : Mask, edge 15 x = score x.val := by decide +kernel
  rw [actual, three]
  simp [gain, eq]

def AllPositive (G : Graph m) (A : Attach m) :=
  ∀ e ∈ edges G, value A e = 1

theorem sumTotal (es : List (Fin m × Fin m)) :
    sumV es (value A) = total (es.map (fun e => (A e.1, A e.2))) := by
  induction es <;> simp_all [sumV, value, total]

theorem fours : delta G o A 4 = (edges G).length ↔ AllPositive G A := by
  rw [actual, four, sumTotal]
  simpa only [List.length_map, List.forall_mem_map, AllPositive, value, edges] using
    saturation ((edges G).map (fun e => (A e.1, A e.2)))


-- Vertex deletion and proper two-colorability of the remaining induced graph.
abbrev Test (m : Nat) := Fin m → Bool
def card (d : Test m) := ((List.finRange m).filter d).length
def Proper (G : Graph m) (d c : Test m) : Prop :=
  ∀ e ∈ edges G, d e.1 = true ∨ d e.2 = true ∨ c e.1 ≠ c e.2

def isolated (G : Graph m) (x : Fin m) : Bool :=
  (edges G).all fun e => x != e.1 && x != e.2

def isolates (G : Graph m) := card (isolated G)

theorem endpoints {e} (he : e ∈ edges G) :
    isolated G e.1 = false ∧ isolated G e.2 = false := by
  constructor <;> apply Bool.eq_false_iff.mpr <;> intro h <;>
    have bad := List.all_eq_true.mp h e he <;> simp at bad

def Cost (G : Graph m) (n : Nat) := ∃ d c, Proper G d c ∧ card d = n

theorem minimum {P : Nat → Prop} (h : ∃ n, P n) :
    ∃ n, P n ∧ ∀ k, P k → n ≤ k := by
  classical
  obtain ⟨n, hn⟩ := h
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases a : ∃ k, k < n ∧ P k
    · obtain ⟨k, hk, hp⟩ := a
      exact ih k hk hp
    · exact ⟨n, hn, fun k hp => Nat.le_of_not_gt fun lt => a ⟨k,lt,hp⟩⟩

theorem best : ∃ n, Cost G n ∧ ∀ k, Cost G k → n ≤ k :=
  minimum ⟨_, (fun _ => true), (fun _ => false), (fun _ _ => .inl rfl), rfl⟩

noncomputable def tau (G : Graph m) := (best G).choose

theorem compare (d : Test m) (f : Fin m → Int)
    (h : ∀ x, (if d x then (1:Int) else 0) ≤
        f x + (if isolated G x then 1 else 0)) :
    (card d : Int) ≤ sumV (List.finRange m) f + isolates G := by
  unfold card isolates sumV
  unfold card
  generalize List.finRange m = xs
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x
    cases a : d x <;> cases b : isolated G x <;>
      simp [a,b] at hx ⊢ <;> omega


def deleted (x : Mask) := score x.val == 1
def color (x : Mask) := code x == 0

theorem necLocal : ∀ x y : Mask, edge x y = 1 →
    deleted x = true ∨ deleted y = true ∨ color x ≠ color y := by decide +kernel

theorem negLocal : ∀ x y : Mask, edge x y = 1 →
    score x.val ≠ -1 ∧ score y.val ≠ -1 := by decide +kernel

theorem necessary (h : AllPositive G A) :
    (tau G : Int) ≤ gain A + isolates G := by
  let d := fun x => deleted (A x)
  have hp : Proper G d (fun x => color (A x)) :=
    fun e he => necLocal _ _ (h e he)
  have le : tau G ≤ card d := (best G).choose_spec.2 _ ⟨_,_,hp,rfl⟩
  have cmp := compare G d (fun v => score (A v).val) (by
    intro x
    have hn : score (A x).val = -1 → isolated G x = true := by
      intro hn
      apply List.all_eq_true.mpr
      intro e he
      obtain ⟨l,r⟩ := negLocal _ _ (h e he)
      have a : x ≠ e.1 := fun eq => l (eq ▸ hn)
      have b : x ≠ e.2 := fun eq => r (eq ▸ hn)
      simp [a,b]
    have low := (show ∀ u : Mask, -1 ≤ score u.val by decide +kernel) (A x)
    unfold d deleted
    cases hi : isolated G x <;> simp [hi] at hn ⊢ <;> split <;> omega)
  unfold gain
  omega

def paint (i d c : Bool) : Mask :=
  if i then 3 else if d then 5 else if c then 7 else 13

theorem paintLocal : ∀ a b c d : Bool, a = true ∨ b = true ∨ c ≠ d →
    edge (paint false a c) (paint false b d) = 1 := by decide +kernel

def Valid (x : Mask) := x = 3 ∨ x = 5 ∨ x = 7 ∨ x = 13
instance (x : Mask) : Decidable (Valid x) := by unfold Valid; infer_instance

theorem initial : ∃ B : Attach m, AllPositive G B ∧ (∀ x, Valid (B x)) ∧
    gain B ≤ (tau G : Int) - isolates G := by
  obtain ⟨d,c,hp,hd⟩ := (best G).choose_spec.1
  let B := fun x => paint (isolated G x) (d x) (c x)
  refine ⟨B, ?_, fun x => (show ∀ i j k : Bool, Valid (paint i j k) by decide) _ _ _, ?_⟩
  · intro e he
    obtain ⟨l,r⟩ := endpoints G he
    simp only [value, B, l, r]
    exact paintLocal _ _ _ _ (hp e he)
  · change card d = tau G at hd
    rw [← hd]
    unfold gain sumV isolates card
    generalize List.finRange m = xs
    induction xs with
    | nil => simp
    | cons x xs ih =>
      have loc : score (B x).val ≤ (if d x then 1 else 0) -
          (if isolated G x then 1 else 0) :=
        (show ∀ i j k : Bool, score (paint i j k).val ≤ (if j then 1 else 0) -
          (if i then 1 else 0) by decide +kernel) _ _ _
      cases a : d x <;> cases b : isolated G x <;>
        simp [a,b] at loc ⊢ <;> omega


def promote (x : Mask) : Mask := if x = 3 then 7 else 5

theorem bump : ∀ x : Mask, Valid x → score x.val < 1 →
    Valid (promote x) ∧ score (promote x).val = score x.val + 1 := by decide +kernel

theorem stable : ∀ x y : Mask, Valid x → Valid y → edge x y = 1 →
    edge (promote x) y = 1 ∧ edge x (promote y) = 1 ∧
    edge (promote x) (promote y) = 1 := by decide +kernel

theorem room (h : gain A < (m : Int)) : ∃ x, score (A x).val < 1 := by
  apply Classical.byContradiction
  intro hnone
  have bad (x : Fin m) : 1 ≤ score (A x).val := Int.le_of_not_gt fun lt => hnone ⟨x,lt⟩
  have aux (xs : List (Fin m)) :
      (xs.length : Int) ≤ sumV xs (fun x => score (A x).val) := by
    induction xs with
    | nil => simp [sumV]
    | cons x xs ih =>
      have lt := bad x
      simp [sumV] at ih ⊢
      omega
  have all := aux (List.finRange m)
  simp only [List.length_finRange] at all
  unfold gain at h
  omega

theorem changeOne (B : Attach m) (x : Fin m)
    (same : ∀ y, y ≠ x → B y = A y)
    (inc : score (B x).val = score (A x).val + 1) :
    gain B = gain A + 1 := by
  have aux (xs : List (Fin m)) (hn : xs.Nodup) (hx : x ∈ xs) :
      sumV xs (fun y => score (B y).val) =
      sumV xs (fun y => score (A y).val) + 1 := by
    induction xs with
    | nil => simp at hx
    | cons y ys ih =>
      obtain ⟨ne,nd⟩ := List.nodup_cons.mp hn
      by_cases eq : y = x
      · subst y
        have rest : ys.map (fun z => score (B z).val) =
            ys.map (fun z => score (A z).val) := by
          apply List.map_congr_left
          intro z hz
          rw [same z (fun e => ne (e ▸ hz))]
        simp [sumV, rest, inc, Int.add_assoc, Int.add_comm]
      · have r := ih nd ((List.mem_cons.mp hx).resolve_left (Ne.symm eq))
        simp [sumV, same y eq, Int.add_assoc] at r ⊢
        omega
  exact aux _ (List.nodup_finRange m) (List.mem_finRange x)


theorem successor (pos : AllPositive G A) (ok : ∀ x, Valid (A x))
    (h : gain A < (m : Int)) :
    ∃ B : Attach m, AllPositive G B ∧ (∀ x, Valid (B x)) ∧ gain B = gain A + 1 := by
  obtain ⟨x,hx⟩ := room A h
  obtain ⟨good,inc⟩ := bump (A x) (ok x) hx
  let B := fun y => if y = x then promote (A x) else A y
  refine ⟨B, ?_, ?_, changeOne A B x (fun y hy => by simp [B, hy]) (by simpa [B] using inc)⟩
  · intro e he
    obtain ⟨l,r,b⟩ := stable _ _ (ok e.1) (ok e.2) (pos e he)
    unfold value B
    by_cases hu : e.1 = x
    · by_cases hv : e.2 = x
      · simpa only [hu,hv,ite_true] using b
      · simpa only [hu,ite_true,ite_eq_right hv] using l
    · by_cases hv : e.2 = x
      · simpa only [hv,ite_true,ite_eq_right hu] using r
      · simpa only [value,ite_eq_right hu,ite_eq_right hv] using pos e he
  · intro y
    by_cases hy : y = x
    · simpa [B,hy] using good
    · simpa [B,hy] using ok y

theorem reach (n : Nat) (pos : AllPositive G A) (ok : ∀ x, Valid (A x))
    (h : gain A + n ≤ (m : Int)) :
    ∃ B, AllPositive G B ∧ gain B = gain A + n := by
  induction n generalizing A with
  | zero => exact ⟨A,pos,by simp⟩
  | succ n ih =>
    obtain ⟨B,hb,hv,eq⟩ := successor G A pos ok (by omega)
    obtain ⟨C,hc,eq'⟩ := ih B hb hv (by omega)
    exact ⟨C,hc,by omega⟩

/-- Signed saturation for the two full graphs with either status of 03 and 12. -/
theorem signed_saturation (t : Int) (ht : t ≤ (m : Int)) :
    (∃ B : Attach m, delta G o B 3 = t ∧ delta G o B 4 = (edges G).length) ↔
    (tau G : Int) ≤ (isolates G : Int) + t := by
  constructor
  · rintro ⟨B,h3,h4⟩
    rw [triangles] at h3
    have h := necessary G B ((fours G o B).mp h4)
    omega
  · intro h
    obtain ⟨B,pos,ok,lo⟩ := initial G
    obtain ⟨C,hc,eq⟩ := reach G B (t - gain B).toNat pos ok (by omega)
    exact ⟨C, (triangles G o C).trans (by omega), (fours G o C).mpr hc⟩

#print axioms signed_saturation
-- Representation checks, independent of the score calculations.
theorem simple (b : Bool) :
    (∀ u v, full G o A b u v = full G o A b v u) ∧
    (∀ u, full G o A b u u = false) := by
  have T : ∀ a c d : Bool, ∀ i j : Terminal,
      terminal (a,c) d i j = terminal (a,c) d j i ∧
      terminal (a,c) d i i = false := by decide +kernel
  constructor
  · intro u v
    cases u <;> cases v
    · exact (T o.1 o.2 b _ _).1
    · rfl
    · rfl
    · exact G.symm _ _
  · intro u
    cases u with
    | inl i => exact (T o.1 o.2 b i i).2
    | inr x => exact G.loopless x

theorem enumeration :
    (vertices m).Nodup ∧ ∀ v : Vertex m, v ∈ vertices m := by
  have inj (xs : List (Fin m)) (h : xs.Nodup) :
      (xs.map (Sum.inr : Fin m → Vertex m)).Nodup := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      obtain ⟨l,r⟩ := List.nodup_cons.mp h
      simp [l, ih r]
  constructor
  · unfold vertices
    refine List.nodup_append.mpr ⟨inj _ (List.nodup_finRange m), ?_, ?_⟩
    · simp
    · simp
  · intro v
    cases v with
    | inr x => simp [vertices, List.mem_finRange]
    | inl i =>
      have ht : ∀ j : Terminal, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by decide
      simpa [vertices] using ht i

theorem adjacency (x y : Fin m) :
    G.adj x y = true ↔ (x,y) ∈ edges G ∨ (y,x) ∈ edges G := by
  have aux (xs : List (Fin m)) :
      ((x,y) ∈ pairs G xs ∨ (y,x) ∈ pairs G xs) ↔
      x ∈ xs ∧ y ∈ xs ∧ G.adj x y = true := by
    induction xs with
    | nil => simp [pairs]
    | cons u us ih =>
      by_cases eq : x = y
      · subst y
        simp [G.loopless] at ih
        simp [pairs, ih, G.loopless]
        grind [Graph.loopless]
      · simp only [pairs, List.mem_append, List.mem_map, List.mem_filter, Prod.mk.injEq,
          List.mem_cons]
        grind [Graph.symm]
  simpa [edges, List.mem_finRange] using (aux (List.finRange m)).symm


theorem isolated_iff (x : Fin m) :
    isolated G x = true ↔ ∀ y, G.adj x y = false := by
  constructor
  · intro hx y
    apply Bool.eq_false_iff.mpr
    intro he
    rcases (adjacency G x y).mp he with h | h
    · exact Bool.noConfusion (hx.symm.trans (endpoints G h).1)
    · exact Bool.noConfusion (hx.symm.trans (endpoints G h).2)
  · intro none
    apply List.all_eq_true.mpr
    intro e he
    have left : x ≠ e.1 := by
      intro h
      have eq := (adjacency G e.1 e.2).mpr (.inl he)
      rw [← h, none] at eq
      contradiction
    have right : x ≠ e.2 := by
      intro h
      have eq := (adjacency G e.2 e.1).mpr (.inr he)
      rw [← h, none] at eq
      contradiction
    simp [left,right]

theorem proper_iff (d c : Test m) :
    Proper G d c ↔ ∀ u v, G.adj u v = true →
      d u = false → d v = false → c u ≠ c v := by
  constructor
  · intro hp u v h du dv
    rcases (adjacency G u v).mp h with he | he
    · simpa [du,dv] using hp (u,v) he
    · exact Ne.symm (by simpa [du,dv] using hp (v,u) he)
  · intro hp e he
    have h := hp e.1 e.2 ((adjacency G e.1 e.2).mpr (.inl he))
    cases du : d e.1 <;> cases dv : d e.2 <;> simp_all

theorem count_zero {V : Type} (adj : V → V → Bool) (p : V → Bool) (xs : List V) :
    count adj p 0 xs = 1 := by
  induction xs <;> simp_all [count]

theorem count_one {V : Type} (adj : V → V → Bool) (p : V → Bool) (xs : List V) :
    count adj p 1 xs = ((xs.filter p).length : Int) := by
  induction xs with
  | nil => simp [count]
  | cons x xs ih =>
    cases h : p x <;> simp [count, ih, h, count_zero]

theorem edge_count (xs : List (Fin m)) :
    count G.adj (fun _ => true) 2 xs = ((pairs G xs).length : Int) := by
  induction xs with
  | nil => simp [count, pairs]
  | cons x xs ih => simp [count, ih, count_one, pairs, Int.add_comm]

theorem maxGain : gain A ≤ (m : Int) := by
  have aux (xs : List (Fin m)) :
      sumV xs (fun x => score (A x).val) ≤ (xs.length : Int) := by
    induction xs with
    | nil => simp [sumV]
    | cons x xs ih =>
      have hi := (show ∀ v : Mask, score v.val ≤ 1 by decide +kernel) (A x)
      simp [sumV] at ih ⊢
      omega
  simpa [gain] using aux (List.finRange m)

/-- Exact interval form, with no restrictions on the integer t.
    All three counts use the same complete-subset recursion. -/
theorem theorem3 (t : Int) :
    (∃ B : Attach m,
      cliques G o B true 3 - cliques G o B false 3 = t ∧
      cliques G o B true 4 - cliques G o B false 4 =
        count G.adj (fun _ => true) 2 (List.finRange m)) ↔
    (tau G : Int) - isolates G ≤ t ∧ t ≤ (m : Int) := by
  rw [edge_count]
  change (∃ B : Attach m, delta G o B 3 = t ∧ delta G o B 4 = (edges G).length) ↔ _
  constructor
  · rintro ⟨B,h3,h4⟩
    have upper : t ≤ (m : Int) := h3 ▸ (triangles G o B).symm ▸ maxGain B
    have low := (signed_saturation G o t upper).mp ⟨B,h3,h4⟩
    omega
  · rintro ⟨lo,hi⟩
    exact (signed_saturation G o t hi).mpr (by omega)

#print axioms theorem3
end T3
end Switch

