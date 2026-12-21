import Targets
import Disclosure
import Corollary

namespace Penalty.Targets

-- For fixed A, interleave the three lifts of each eligible residue.
def second (m P A i : Nat) :=
  (A + (P+3+3*(i/3))) % (2*m) + (2*m)*(i%3)

def rank (m P A B : Nat) :=
  (offset m P A B).toNat - (P+3) + B/(2*m)

theorem multiple {P m A B : Nat} (hp : P%3=0) :
    offset m P A B % 3 = 0 := by
  unfold offset
  rw [Int.emod_def _ (6*(m:Int))]
  have h : (P:Int) = 3*(P/3:Nat) := by omega
  generalize (P:Int)*((B:Int)-A)/(6*(m:Int)) = z
  rw [h,show 3*((P/3:Nat):Int)*((B:Int)-A) - 6*(m:Int)*z =
    3*(((P/3:Nat):Int)*((B:Int)-A) - 2*m*z) by grind]
  omega

theorem liftResidue {A B m P r : Nat} (eq : P=2*m+1) (hp : P%3=0)
    (hr : r%3=0) (lt : r < 6*m)
    (h : B%(2*m) = (A+r)%(2*m)) : offset m P A B = r := by
  have z : ∃ z : Int, (B:Int)-A = r+2*(m:Int)*z := by
    have a := Nat.mod_add_div B (2*m)
    have b := Nat.mod_add_div (A+r) (2*m)
    rw [h] at a
    refine ⟨((B/(2*m):Nat):Int)-((A+r)/(2*m):Nat),?_⟩
    rw [Int.mul_sub]
    norm_cast
    omega
  obtain ⟨z,hz⟩ := z
  have p : (P:Int)=3*(P/3:Nat) := by omega
  have u : (r:Int)=3*(r/3:Nat) := by omega
  have v : (P:Int)=2*(m:Int)+1 := by omega
  unfold offset
  rw [hz,show (P:Int)*(r+2*(m:Int)*z) =
    (r:Int)+6*(m:Int)*(((r/3:Nat):Int)+((P/3:Nat):Int)*z) by
      rw [Int.mul_add,show (P:Int)*r=(r:Int)+6*(m:Int)*((r/3:Nat):Int) by
        rw [v,u]; grind, p]
      grind,Int.add_mul_emod_self_left]
  exact Int.emod_eq_of_lt (by omega) (by omega)

theorem projectResidue {A B m P : Nat} (eq : P=2*m+1)
    (h : Far m P A B) : B%(2*m) = (A+(offset m P A B).toNat)%(2*m) := by
  have nn : 0 ≤ offset m P A B := by unfold Far at h; omega
  rw [← Int.ofNat_inj,Int.natCast_emod,Int.natCast_emod,
    Int.natCast_add,Int.toNat_of_nonneg nn]
  unfold offset
  rw [Int.emod_def _ (6*(m:Int))]
  generalize (P:Int)*((B:Int)-A)/(6*(m:Int)) = z
  have e : (P:Int) = 2*(m:Int)+1 := by omega
  rw [show (A:Int)+((P:Int)*((B:Int)-A)-6*(m:Int)*z) =
    (B:Int)+((2*m:Nat):Int)*((B:Int)-A-3*z) by rw [e]; simp; grind,
    Int.add_mul_emod_self_left]

theorem enumerateSecond {m P i : Nat} (A : Nat) (eq : P=2*m+1) (hp : P%3=0)
    (hi : i < P-6) :
    second m P A i < 6*m ∧ Far m P A (second m P A i) ∧
    rank m P A (second m P A i) = i := by
  have pos : 0 < 2*m := by omega
  have rem := Nat.mod_lt (A+(P+3+3*(i/3))) pos
  have off : offset m P A (second m P A i) = ((P+3+3*(i/3):Nat):Int) := by
    apply liftResidue eq hp (by omega) (by omega)
    unfold second
    rw [Nat.add_mul_mod_self_left,Nat.mod_mod]
  have div : second m P A i / (2*m) = i%3 := by
    unfold second
    rw [Nat.add_mul_div_left _ _ pos,Nat.div_eq_of_lt rem,Nat.zero_add]
  have mul := Nat.mul_le_mul_left (2*m) (show i%3 ≤ 2 by omega)
  refine ⟨?_,?_,?_⟩
  · unfold second; omega
  · unfold Far; omega
  · unfold rank; omega

theorem recoverSecond {m P A B : Nat} (eq : P=2*m+1) (hp : P%3=0)
    (hb : B < 6*m) (f : Far m P A B) :
    rank m P A B < P-6 ∧ second m P A (rank m P A B) = B := by
  have d : B/(2*m) < 3 := (Nat.div_lt_iff_lt_mul (by omega)).mpr (by omega)
  have dn : 0 ≤ ((B/(2*m):Nat):Int) := Int.natCast_nonneg _
  have h := projectResidue eq f
  have v := multiple (m:=m) (A:=A) (B:=B) hp
  unfold Far at f
  have a : P+3+3*(rank m P A B/3) = (offset m P A B).toNat := by
    unfold rank; omega
  have b : rank m P A B%3=B/(2*m) := by unfold rank; omega
  refine ⟨by unfold rank; omega,?_⟩
  unfold second
  rw [a,b,← h,Nat.mod_add_div]

-- The two inverse identities below witness the exact cardinality.
def eligible (m P : Nat) (p : Nat × Nat) :=
  p.1 < 6*m ∧ p.2 < 6*m ∧ p.1 ≠ p.2 ∧ Far m P p.1 p.2

def enumerate (m P n : Nat) : Nat × Nat :=
  let A := n/(P-6)
  (A,second m P A (n%(P-6)))

def number (m P : Nat) (p : Nat × Nat) :=
  p.1*(P-6) + rank m P p.1 p.2

def Exactly (S : Nat × Nat → Prop) (n : Nat) :=
  ∃ (e : Nat → Nat × Nat) (d : Nat × Nat → Nat),
    (∀ i, i < n → S (e i) ∧ d (e i) = i) ∧
    (∀ p, S p → d p < n ∧ e (d p) = p)

theorem targetCount {m k : Nat} (hk : 3 ≤ k) (eq : 3^k=2*m+1) :
    Exactly (eligible m (3^k)) (6*m*(3^k-6)) := by
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  have pos : 0 < 3^k-6 := by omega
  have hp : 3^k%3=0 := by
    cases k with
    | zero => omega
    | succ k => rw [Nat.pow_succ]; omega
  refine ⟨enumerate m (3^k),number m (3^k),?_,?_⟩
  · intro i hi
    have ha := (Nat.div_lt_iff_lt_mul pos).mpr hi
    obtain ⟨hb,f,r⟩ := enumerateSecond (i/(3^k-6)) eq hp (Nat.mod_lt i pos)
    refine ⟨⟨ha,hb,?_,f⟩,?_⟩
    · intro e
      change i/(3^k-6) = second m (3^k) _ _ at e
      rw [← e] at f
      unfold Far offset at f
      rw [Int.sub_self,Int.mul_zero,Int.zero_emod] at f
      omega
    · unfold number enumerate
      dsimp only
      rw [r,Nat.mul_comm,Nat.div_add_mod]
  · rintro ⟨A,B⟩ ⟨ha,hb,_,f⟩
    obtain ⟨l,r⟩ := recoverSecond eq hp hb f
    change A < 6*m at ha
    have d : number m (3^k) (A,B)/(3^k-6) = A := by
      unfold number
      dsimp only
      rw [Nat.add_comm,Nat.mul_comm,Nat.add_mul_div_left _ _ pos,
        Nat.div_eq_of_lt l,Nat.zero_add]
    have mod : number m (3^k) (A,B)%(3^k-6) = rank m (3^k) A B := by
      unfold number
      dsimp only
      rw [Nat.add_comm,Nat.mul_comm,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt l]
    refine ⟨(Nat.div_lt_iff_lt_mul pos).mp (by rw [d]; exact ha),?_⟩
    unfold enumerate
    dsimp only
    rw [d,mod,r]

-- Both results with no arithmetic hypotheses other than the threshold.
theorem versionTwo (k : Nat) (hk : 3 ≤ k) :
    ∃ m : Nat, 3^k = 2*m+1 ∧ 6*m = 3*(3^k-1) ∧
      (∀ r, Minimum (Delayed m r) (2*k+1+min r k)) ∧
      Exactly (eligible m (3^k)) (6*m*(3^k-6)) ∧
      3*(3^k-6)+14 = 6*m-1 ∧
      ∀ A B, eligible m (3^k) (A,B) →
        (∀ t, physicalFull A B m t → 2*k+1 ≤ t) ∧
        (∀ t, physicalReports A B m t → 3*k+1 ≤ t) := by
  obtain ⟨m,eq,_⟩ := Penalty.family k hk
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  exact ⟨m,eq,by omega,disclosureCurve hk eq,targetCount hk eq,by omega,
    fun _ _ h => lowerBounds hk eq h.2.2.2⟩

-- No external reachability, positivity or minimum-existence assumption.
theorem versionThree (k : Nat) (hk : 3 ≤ k) :
    ∃ m : Nat, 3^k = 2*m+1 ∧ 6*m = 3*(3^k-1) ∧
      (∀ r, Minimum (Delayed m r) (2*k+1+min r k)) ∧
      Exactly (eligible m (3^k)) (6*m*(3^k-6)) ∧
      ∃ pos : 0 < m, ∀ A B, eligible m (3^k) (A,B) →
        let g := three m A B pos
        (∀ r t, g.D r t → 2*k+1+min r k ≤ t) ∧
        (g.D 0 (2*k+1) → ∀ r, Minimum (g.D r) (2*k+1+min r k)) := by
  obtain ⟨m,eq,n,curve,count,_⟩ := versionTwo k hk
  have big : 27 ≤ 3^k := Nat.pow_le_pow_right (by decide : 0 < 3) hk
  have pos : 0 < m := by omega
  exact ⟨m,eq,n,curve,count,pos,fun _ _ h => disclosureLower hk eq h.2.2.2 pos⟩

#print axioms versionThree
#print axioms targetCount
#print axioms versionTwo
end Penalty.Targets
