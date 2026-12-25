import Lean

namespace LMLM.Meta

/-! 
  LMLM Lean metaprogramming utilities.
  Provides binder rendering and hierarchical name transformation.
-/

/-- Return the opening and closing delimiters for a binder. -/
def binderBrackets (bi : BinderInfo) : String × String :=
  BinderInfo.brackets bi

/-- Render a binder name using its BinderInfo delimiters. -/
def renderBinder (bi : BinderInfo) (name : String) : String :=
  let (left, right) := binderBrackets bi
  left ++ name ++ right

/-- Replace the Mathlib.NumberTheory namespace prefix. -/
def renameMathlibPrefix (n : Name) : Option Name :=
  if n == `Mathlib.NumberTheory then
    some `LMLM.NumberTheory
  else
    none

/-- Transform a hierarchical name using its longest matching prefix. -/
def transformName (f : Name → Option Name) (n : Name) : Name :=
  Name.mapPrefix f n

/-- Transform Mathlib names into the LMLM namespace. -/
def migrateName (n : Name) : Name :=
  transformName renameMathlibPrefix n

/-! ## Verification -/

/-- Implicit binder rendering. -/
example : renderBinder BinderInfo.implicit "α" = "{α}" := by
  rfl

/-- Instance binder rendering. -/
example : renderBinder BinderInfo.instImplicit "Inhabited α" =
    "[Inhabited α]" := by
  rfl

/-- Namespace transformation. -/
example :
    migrateName `Mathlib.NumberTheory.Padics.Basic =
    `LMLM.NumberTheory.Padics.Basic := by
  rfl

/-- Unmatched names remain unchanged. -/
example :
    migrateName `Mathlib.Algebra.Group.Basic =
    `Mathlib.Algebra.Group.Basic := by
  rfl

end LMLM.Meta
