import Rotary

/-! Common interfaces for the constructive marker bound. -/
namespace Rotary

def Legal (m : Nat) : Nat → List Nat → Prop
  | r, [] => r = m
  | r, p :: ps => 0 < p ∧ p ≤ r+1 ∧ 3*p ≤ m+1 ∧ Legal m (r+p) ps

def Spaced (m e : Nat) (ps : List Nat) : Prop :=
  ps.Nodup ∧ Legal m e ps

def Gap (M : List Nat) (x p : Nat) : Prop :=
  0 < p ∧ p ≤ x ∧ x-p ∈ M ∧ ∀ y ∈ M, y < x → y ≤ x-p

structure Track (m e : Nat) (M : List Nat) : Prop where
  home : 0 ∈ M
  top : m-e ∈ M
  bound : ∀ x ∈ M, x ≤ m-e
  gaps : ∀ x ∈ M, 0 < x → ∃ p, Gap M x p ∧ x+p ≤ m+1 ∧ 3*p ≤ m+1
  unique : ∀ x ∈ M, ∀ y ∈ M, ∀ p, Gap M x p → Gap M y p → x = y

end Rotary
