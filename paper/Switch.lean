import Std

/- Local certificates for Lemma 2 and Theorem 3. No Mathlib dependency. -/
namespace Switch
abbrev Mask := Fin 16

def pair (x : Nat) (i j : Nat) : Int :=
  if x.testBit i && x.testBit j then 1 else 0

def score (x : Nat) : Int :=
  pair x 0 2 + pair x 1 3 - pair x 0 1 - pair x 2 3

def edge (x y : Mask) := score (x.val &&& y.val)

def code (x : Mask) : Nat :=
  match x.val with
  | 3 | 7 | 11 | 15 => 0
  | 12 | 13 | 14 => 3
  | _ => 1

def dist (x y : Mask) : Int :=
  (if (code x).testBit 0 == (code y).testBit 0 then 0 else 1) +
  (if (code x).testBit 1 == (code y).testBit 1 then 0 else 1)

set_option maxRecDepth 10000
set_option maxHeartbeats 8000000

theorem twoCuts : ∀ x y : Mask, ∀ a b : Bool,
    2 * edge x y ≤ (if a || b then 2 else dist x y) +
      (if a then 0 else score x.val) + (if b then 0 else score y.val) := by
  decide +kernel

-- Collapse arbitrary attachments to four canonical representatives.
def canon (x : Mask) : Mask :=
  if score x.val = -1 then 3 else if score x.val = 1 then 5
  else if code x = 0 then 7 else 13

theorem preserves : ∀ x : Mask, score (canon x).val = score x.val := by
  decide +kernel

theorem positive : ∀ x y : Mask, edge x y = 1 →
    edge (canon x) (canon y) = 1 := by
  decide +kernel

theorem fourLabels : ∀ x y : Mask,
    edge (canon x) (canon y) = 1 ↔
    canon x ≠ 3 ∧ canon y ≠ 3 ∧
      (canon x = 5 ∨ canon y = 5 ∨ canon x ≠ canon y) := by
  decide +kernel

theorem bounded : ∀ x y : Mask, edge x y ≤ 1 := by decide +kernel

-- An arbitrary list permits any number of exterior edges.
def total : List (Mask × Mask) → Int
  | [] => 0
  | (x,y) :: rest => edge x y + total rest

theorem saturation (es : List (Mask × Mask)) :
    total es = (es.length : Int) ↔ ∀ e ∈ es, edge e.1 e.2 = 1 := by
  induction es with
  | nil => simp [total]
  | cons e es ih =>
    have upper : total es ≤ (es.length : Int) := by
      clear ih
      induction es with
      | nil => simp [total]
      | cons a tail hyp =>
        have := bounded a.1 a.2
        simp only [total, List.length_cons, Int.natCast_add, Int.natCast_one]
        omega
    have := bounded e.1 e.2
    simp only [total, List.length_cons, Int.natCast_add, Int.natCast_one,
      List.forall_mem_cons, ← ih]
    omega

#print axioms twoCuts
#print axioms preserves
#print axioms positive
#print axioms fourLabels
#print axioms saturation
end Switch
