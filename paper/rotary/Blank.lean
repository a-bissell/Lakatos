import Rotary
namespace Rotary

def slot (n : Nat) (y : Int) : Nat := (y % (n : Int)).toNat
def Lit (n : Nat) (M : List Nat) (y : Int) : Prop := slot n y ∈ M

structure Blank (n m e : Nat) (M : List Nat) (z : Nat → Int) : Prop where
  zero : z 0 = 0
  lip : ∀ i j : Nat, i ≤ j → j ≤ m → z i - ((j : Int) - i) ≤ z j ∧ z j ≤ z i + ((j : Int) - i)
  cover : ∀ t : Nat, 1 ≤ t → t ≤ m → ∀ y : Int,
    (m : Int) - t + 1 ≤ y + z t → y + z t ≤ (m : Int) + t - e →
    ∃ i : Nat, i < t ∧ Lit n M (y + z i)
  suffix : ∀ k : Nat, k ≤ m → ∃ p : Policy (m-k), ∀ y : Int,
    (∀ i : Nat, i < k → ¬ Lit n M (y + z i)) →
    run n M.contains (m-k) p (slot n (y + z k)) = 0

end Rotary
