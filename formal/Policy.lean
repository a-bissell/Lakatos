import Information

namespace Penalty.Replay

-- An action specifies the rank of every pile, including unreported piles.
abbrev Action := {p : Fin 3 → Fin 3 // order p}

-- The two arguments are the current ordered reports. The subtree remembers
-- the history. No position is an argument to the decision function.
def Policy : Nat → Type
  | 0 => Unit
  | t+1 => Fin 3 → Fin 3 → Action × Policy t

def pile (x : Nat) : Fin 3 := ⟨x%3, by omega⟩

-- q is the pile size. Every third card after x lands on top of it.
def land (q : Nat) (a : Action) (x : Nat) :=
  (a.val (pile x)).val * q + (3*q-1-x)/3

def play (q : Nat) : (t : Nat) → Policy t → Nat → Nat → Nat × Nat
  | 0, _, x, y => (x,y)
  | t+1, P, x, y =>
    let branch := P (pile x) (pile y)
    play q t branch.2 (land q branch.1 x) (land q branch.1 y)

def disclosed (q t : Nat) :=
  ∀ x y, x < 3*q → y < 3*q → x ≠ y → ∃ P : Policy t,
    play q t P x y = (0,3*q/2)

def hidden (q t : Nat) :=
  ∃ P : Policy t, ∀ x y, x < 3*q → y < 3*q → x ≠ y →
    play q t P x y = (0,3*q/2)

theorem land_eq (m : Nat) (a : Action) (x : Nat) :
    land (2*m) a x = deal m (a.val (pile x)).val x := by
  unfold land deal
  rw [Nat.mul_comm _ (2*m)]
  omega

theorem inDeck {q x : Nat} (hx : x < 3*q) (a : Action) : land q a x < 3*q := by
  have h := Nat.mul_le_mul_right q (show (a.val (pile x)).val ≤ 2 by omega)
  unfold land
  omega

theorem noCollision {q x y : Nat} (hx : x < 3*q) (hy : y < 3*q)
    (a : Action) (h : land q a x = land q a y) : x = y := by
  unfold land at h
  have e : (a.val (pile x)).val = (a.val (pile y)).val := by
    rcases Nat.lt_trichotomy (a.val (pile x)).val (a.val (pile y)).val with l|l|l
    · have := Nat.mul_le_mul_right q l
      rw [Nat.succ_mul] at this
      omega
    · exact l
    · have := Nat.mul_le_mul_right q l
      rw [Nat.succ_mul] at this
      omega
  rw [e] at h
  have r : x%3 = y%3 := congrArg Fin.val (a.property.1 _ _ (Fin.ext e))
  omega

theorem replay {m t : Nat} (S : Belief) :
    Physical m t S ↔ ∃ P : Policy t, ∀ x y, S x y →
      play (2*m) t P x y = (0,3*m) := by
  induction t generalizing S with
  | zero =>
    constructor
    · intro h
      exact ⟨(),fun x y s => Prod.ext (h x y s).1 (h x y s).2⟩
    · rintro ⟨P,h⟩ x y s
      exact Prod.mk.inj (h x y s)
  | succ t ih =>
    constructor
    · intro h
      have choose : ∀ i j : Fin 3, ∃ d : Action × Policy t, ∀ x y, S x y →
          pile x = i → pile y = j →
          play (2*m) t d.2 (land (2*m) d.1 x) (land (2*m) d.1 y) = (0,3*m) := by
        intro i j
        obtain ⟨a,b,L,H⟩ := h i j i.isLt j.isLt
        obtain ⟨p,O,rfl,rfl⟩ := (legal_iff_order i.isLt j.isLt).mp L
        obtain ⟨P,W⟩ := (ih _).mp H
        refine ⟨(⟨p,O⟩,P),?_⟩
        rintro x y s rfl rfl
        rw [land_eq,land_eq]
        exact W _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩
      refine ⟨fun i j => Classical.choose (choose i j),?_⟩
      intro x y s
      exact Classical.choose_spec (choose (pile x) (pile y)) x y s rfl rfl
    · rintro ⟨P,W⟩ i j hi hj
      let d := P ⟨i,hi⟩ ⟨j,hj⟩
      refine ⟨_,_,(legal_iff_order hi hj).mpr ⟨d.1.val,d.1.property,rfl,rfl⟩,
        (ih _).mpr ⟨d.2,?_⟩⟩
      rintro _ _ ⟨x,y,s,rfl,rfl,rfl,rfl⟩
      have h := W x y s
      rw [play] at h
      dsimp only at h
      rw [land_eq,land_eq] at h
      exact h


theorem fullReplay (m t : Nat) : disclosed (2*m) t ↔ physicalFull m t := by
  unfold disclosed physicalFull
  rw [show 3*(2*m)/2=3*m by omega, show 3*(2*m)=6*m by omega]
  constructor
  · intro h x y hx hy ne
    obtain ⟨P,W⟩ := h x y hx hy ne
    apply (replay _).mpr
    refine ⟨P,?_⟩
    rintro _ _ ⟨rfl,rfl⟩
    exact W
  · intro h x y hx hy ne
    obtain ⟨P,W⟩ := (replay _).mp (h x y hx hy ne)
    exact ⟨P,W x y ⟨rfl,rfl⟩⟩

theorem reportReplay (m t : Nat) : hidden (2*m) t ↔ physicalReports m t := by
  unfold hidden physicalReports
  rw [replay, show 3*(2*m)/2=3*m by omega, show 3*(2*m)=6*m by omega]
  simp [interval]

-- State the two upper bounds and EVERY shorter-horizon failure explicitly.
-- No belief sets, automaton, positive coordinates or minimum predicate occur here.
theorem intended (k : Nat) (hk : 3 ≤ k) :
    let q := 3^k-1
    3^k < 3*q ∧ 3*q ≤ 3^(k+1) ∧
    disclosed q (2*k+1) ∧ (∀ t, t < 2*k+1 → ¬ disclosed q t) ∧
    hidden q (3*k+1) ∧ (∀ t, t < 3*k+1 → ¬ hidden q t) ∧
    (3*k+1)-(2*k+1) = k := by
  obtain ⟨m,eq,_⟩ := family k hk
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  obtain ⟨⟨F,LF⟩,⟨R,LR⟩,_⟩ := physicalDepths hk eq
  dsimp only
  rw [show 3^k-1=2*m by omega, Nat.pow_succ 3 k]
  refine ⟨by omega,by omega,(fullReplay m _).mpr F,?_,(reportReplay m _).mpr R,?_,by omega⟩
  · intro t lt h
    exact Nat.not_le_of_gt lt (LF t ((fullReplay m t).mp h))
  · intro t lt h
    exact Nat.not_le_of_gt lt (LR t ((reportReplay m t).mp h))

#print axioms intended
-- Negative control at k = 2. Search all compatible rank pairs on 24 cards.
private def possible : Nat → Nat → Nat → Bool
  | 0, x, y => x == 0 && y == 12
  | t+1, x, y =>
    [0,1,2].any fun a => [0,1,2].any fun b =>
      ((x%3 == y%3) == (a == b)) && possible t (step 4 a x) (step 4 b y)

private theorem necessary {t x y : Nat} (h : Reach 4 t x y) :
    possible t x y = true := by
  induction t generalizing x y with
  | zero => simp [possible,Reach] at *; exact h
  | succ t ih =>
    obtain ⟨a,b,⟨ha,hb,e⟩,H⟩ := h
    rw [possible,List.any_eq_true]
    refine ⟨a,by simp; omega,List.any_eq_true.mpr ⟨b,by simp; omega,
      Bool.and_eq_true_iff.mpr ⟨?_,ih H⟩⟩⟩
    apply beq_iff_eq.mpr
    apply Bool.eq_iff_iff.mpr
    simpa only [beq_iff_eq] using e

theorem boundary : ¬ disclosed 8 5 := by
  intro h
  have H := (fullReplay 4 5).mp h 0 15 (by decide) (by decide) (by decide)
  have R : Reach 4 5 23 8 :=
    (point (m:=4) (t:=5) (x:=0) (y:=15) (by decide) (by decide)).mp H
  have fail : possible 5 23 8 = false := by decide +kernel
  exact Bool.noConfusion ((necessary R).symm.trans fail)

-- Controls for the independent terminal and transition checks.
private def sample := Cert.tab.get 0
example : accept sample = true := by decide +kernel
example : accept {sample with states := sample.states.filter (fun z => !(st z).e)} =
    false := by decide +kernel
example : checkOne Cert.tab sample 0 = true := by decide +kernel
example : checkOne Cert.tab {sample with states := []} 0 = false := by decide +kernel

end Penalty.Replay
