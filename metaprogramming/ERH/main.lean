import New.LiteratureInputs.ExternalAdapters
import New.LiteratureInputs.DyadicUnitAdapter
import New.LiteratureInputs.DasguptaKakde
import New.Reduction.EndpointInputs
import New.Reduction.OneSidedBound

/-!
# ERH consequences of the cited declarations in external.lean

These public theorems have no literature-input arguments. The named external
axioms in their dependency reports are the conditional boundary of this project.
Field, character-sign, and half-plane conditions specify the mathematical scope.
`entireRayHeckeL` removes the principal pole; it is not the gamma completion.
-/

noncomputable section
open New NumberField

namespace LiteratureERH

/-- The dyadic arithmetic input follows from the literal unit theorem. -/
theorem dyadicInput (k : Type) [Field k] [NumberField k]
    [NumberField.IsTotallyReal k] : ERH.DKSWAtTwoInput k := by
  intro P s b _
  exact New.OddPart.localizedAnnihilation_of_brumerStark
    (ERH.LiteratureInputs.brumerStarkStatement_of_dkswDyadicUnits b
      (External.dkswDyadicUnits (P.E s) b))

/-- The complete arithmetic input is derived from the two cited Brumer–Stark inputs. -/
theorem arithmeticInputs (k : Type) [Field k] [NumberField k]
    [NumberField.IsTotallyReal k] : ERH.IntegralBrumerStarkInput k :=
  ⟨dyadicInput k, ERHLiteratureInputs.oddInput_of_external (k := k)⟩

/-- Nonvanishing to the right of the critical line for totally real norm twists. -/
theorem totallyReal_normTwist
    (k : Type) [Field k] [NumberField k] [NumberField.IsTotallyReal k]
    (q : ℕ) [NeZero q] (χ : DirichletCharacter ℂ q) {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL k (normRayClassChar k χ) ρ ≠ 0 :=
  ERH.main_of_thetaModel_cubicalSections k
    ERHLiteratureInputs.averagedColmez_from_external (arithmeticInputs k) q χ hρ

/-- The pole-removed Dedekind zeta function of every totally real field. -/
theorem totallyReal_poleRemovedZeta
    (k : Type) [Field k] [NumberField k] [NumberField.IsTotallyReal k]
    {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL k (normRayClassChar k (1 : DirichletCharacter ℂ 1)) ρ ≠ 0 :=
  totallyReal_normTwist k 1 1 hρ

/-- Totally even and totally odd finite-order characters over totally real fields. -/
theorem totallyReal_uniformSign
    (k : Type) [Field k] [NumberField k] [NumberField.IsTotallyReal k]
    {m : Ideal (RingOfIntegers k)} (hm : m ≠ ⊥)
    (χ : DedekindZetaZeroFree.RayClassCharacter k m) (hχ : ERH.IsUniformSign χ)
    {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL k χ ρ ≠ 0 :=
  ERH.uniformSign_of_thetaModel_cubicalSections
    (fun _ _ _ _ ↦ ERHLiteratureInputs.averagedColmez_from_external)
    arithmeticInputs k hm χ hχ hρ

/-- Norm-composed Dirichlet twists over CM fields. -/
theorem cm_normTwist
    (K : Type) [Field K] [NumberField K] [IsCMField K]
    (q : ℕ) [NeZero q] (χ : DirichletCharacter ℂ q) {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL K (normRayClassChar K χ) ρ ≠ 0 := by
  let : NeZero (4 * q) := ⟨mul_ne_zero (by norm_num) (NeZero.ne q)⟩
  exact ERH.main_cm_of_totallyReal K q χ hρ
    (fun F _ _ _ ψ ↦ totallyReal_normTwist F (4 * q) ψ hρ)

/-- The pole-removed Dedekind zeta function of every CM field. -/
theorem cm_poleRemovedZeta
    (K : Type) [Field K] [NumberField K] [IsCMField K]
    {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL K (normRayClassChar K (1 : DirichletCharacter ℂ 1)) ρ ≠ 0 :=
  cm_normTwist K 1 1 hρ

/-- The precise embedding-independent conjugation extension of the norm-twist result. -/
theorem centralConj_normTwist
    (K : Type) [Field K] [NumberField K]
    (hconj : ∀ x : K, ∃ y : K, ∀ φ : K →+* ℂ, φ y = star (φ x))
    (q : ℕ) [NeZero q] (χ : DirichletCharacter ℂ q) {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL K (normRayClassChar K χ) ρ ≠ 0 := by
  let : NeZero (4 * q) := ⟨mul_ne_zero (by norm_num) (NeZero.ne q)⟩
  exact ERH.main_of_centralConj_of_totallyReal K hconj q χ hρ
    (fun F _ _ _ ψ ↦ totallyReal_normTwist F (4 * q) ψ hρ)

/-- The pole-removed zeta function under that same conjugation condition. -/
theorem centralConj_poleRemovedZeta
    (K : Type) [Field K] [NumberField K]
    (hconj : ∀ x : K, ∃ y : K, ∀ φ : K →+* ℂ, φ y = star (φ x))
    {ρ : ℂ} (hρ : 1 / 2 < ρ.re) :
    entireRayHeckeL K (normRayClassChar K (1 : DirichletCharacter ℂ 1)) ρ ≠ 0 :=
  centralConj_normTwist K hconj 1 1 hρ

end LiteratureERH
