import Penalty
namespace Penalty

theorem checkedAt {T U : Tree} (h : checkTree T U = true) (k : Nat) :
    checkNode T (U.get k) = true := by
  induction U generalizing k with
  | leaf => exact h
  | fork l r ih ig =>
    rw [checkTree,Bool.and_eq_true] at h
    rw [Tree.get]
    split
    · exact ih h.1 _
    · exact ig h.2 _

structure Fits (v : Node) (n : Nat) (X Y : Int) : Prop where
  lvl : v.level = min 3 n
  same : v.same=true ↔ X=Y
  mx : v.mx=true ↔ X+1=3^n
  my : v.my=true ↔ Y+1=3^n
  ok : n ≠ 0 → ∀ z ∈ v.states, Good n X Y (st z)

theorem followsGood {v : Node} {n i j : Nat} {X Y : Int} (V : Fits v n X Y)
    (hx : 0 ≤ X ∧ X < 3^n) (hy : 0 ≤ Y ∧ Y < 3^n)
    (qs : List Nat) (w : Nat) (h : follows v i j qs w = true) :
    ∀ z ∈ qs, Good (n+1) (3*X+i) (3*Y+j) (st z) := by
  induction qs generalizing w with
  | nil => simp
  | cons q qs ih =>
    rw [follows,Bool.and_eq_true] at h
    intro z hz
    rcases List.mem_cons.mp hz with rfl|mem
    · have L := V.lvl
      cases n with
      | zero =>
        have x : X=0 := by simp at hx; omega
        have y : Y=0 := by simp at hy; omega
        simp [x,y]
        have e := h.1
        rw [ite_eq_left (by omega)] at e
        exact topGood (of_decide_eq_true e)
      | succ n =>
        have e := h.1
        rw [ite_eq_right (by omega),Bool.and_eq_true,List.contains_iff_mem] at e
        exact moreGood (V.ok (by omega) _ e.1) (of_decide_eq_true e.2)
    · exact ih _ h.2 _ mem



theorem advance {T : Tree} {v : Node} {n : Nat} {X Y : Int}
    (V : Fits v n X Y) (C : checkNode T v = true)
    (hx : 0 ≤ X ∧ X < 3^n) (hy : 0 ≤ Y ∧ Y < 3^n)
    (i j : Nat) (hi : i<3) (hj : j<3) :
    Fits (nextNode T v (3*i+j)) (n+1) (3*X+i) (3*Y+j) := by
  rw [checkNode,Bool.and_eq_true,List.all_eq_true] at C
  have E := C.2 (3*i+j) (by simp; omega)
  unfold checkOne at E
  dsimp only at E
  rw [show (3*i+j)/3=i by omega, show (3*i+j)%3=j by omega] at E
  simp only [Bool.and_eq_true,beq_iff_eq] at E
  obtain ⟨⟨⟨⟨l,s⟩,a⟩,b⟩,f⟩ := E
  refine ⟨?_,?_,?_,?_,fun _ => followsGood V hx hy _ _ f⟩
  · have := V.lvl; omega
  · rw [s,Bool.and_eq_true,V.same,beq_iff_eq]; omega
  · rw [a,Bool.and_eq_true,V.mx,beq_iff_eq,Int.pow_succ]; omega
  · rw [b,Bool.and_eq_true,V.my,beq_iff_eq,Int.pow_succ]; omega

theorem cover {T : Tree} (C : checkTree T T = true) (root : Nat)
    (init : Fits (T.get root) 0 0 0) (n : Nat) (X Y : Int)
    (hx : 0 ≤ X ∧ X < 3^n) (hy : 0 ≤ Y ∧ Y < 3^n) :
    ∃ v, Fits v n X Y ∧ checkNode T v = true := by
  induction n generalizing X Y with
  | zero =>
    simp at hx hy
    have ex : X = 0 := by omega
    have ey : Y = 0 := by omega
    subst X Y
    exact ⟨_,init,checkedAt C root⟩
  | succ n ih =>
    rw [Int.pow_succ] at hx hy
    have a : 0 ≤ X/3 ∧ X/3 < 3^n := by omega
    have b : 0 ≤ Y/3 ∧ Y/3 < 3^n := by omega
    obtain ⟨v,V,H⟩ := ih _ _ a b
    have W := advance V H a b (X%3).toNat (Y%3).toNat (by omega) (by omega)
    rw [show 3*(X/3)+((X%3).toNat:Int)=X by omega,
        show 3*(Y/3)+((Y%3).toNat:Int)=Y by omega] at W
    exact ⟨_,W,checkedAt C _⟩


theorem upper {T : Tree} (C : checkTree T T = true) (root : Nat)
    (init : Fits (T.get root) 0 0 0) {k m : Nat}
    (hk : 3 ≤ k) (eq : 3^k=2*m+1) : Full m (2*k+1) := by
  intro x y hx hy ne
  have p : (3:Int)^k = 2*(m:Int)+1 := by exact_mod_cast eq
  obtain ⟨v,V,H⟩ := cover C root init k ((x:Int)/3) ((y:Int)/3) (by omega) (by omega)
  have lvl : v.level = 3 := by have := V.lvl; omega
  have mx : v.mx ≠ true := fun h => by have := V.mx.mp h; omega
  have my : v.my ≠ true := fun h => by have := V.my.mp h; omega
  have h := (Bool.and_eq_true_iff.mp H).1
  simp [accept,lvl,mx,my,List.any_eq_true] at h
  obtain ⟨z,hz,Z⟩ : ∃ z ∈ v.states, terminal (decide (x%3=y%3)) z = true := by
    by_cases e : x%3=y%3
    · have s : v.same ≠ true := fun b => by have := V.same.mp b; omega
      simp [e]
      exact h.2.resolve_left s
    · simpa [e] using h.1
  simp only [terminal,Bool.and_eq_true,beq_iff_eq] at Z
  obtain ⟨⟨⟨⟨zh,zj⟩,zu⟩,zw⟩,ze⟩ := Z
  obtain ⟨u,t,f,g,c,d,R,tr,hc,hd,D,sg,hu,ht⟩ :=
    V.ok (by omega) z hz m x y 1 0 0 (by simp [p]) (by simp [zh]) (by simp [zj])
      (by simp [ze])
  rw [show 2*k+1=k+1+k by omega]
  apply runThen R
  have A := trAdd (a := c%3) (b := d%3) tr (by omega) (by omega) D
  have U : c%3+3*f=(u:Int) := by omega
  rw [U] at A
  apply finish _ A
  rcases sg with s|s <;> rw [s,p] at ht <;> omega

end Penalty
