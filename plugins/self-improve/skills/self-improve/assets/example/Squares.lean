-- Reference port of sum(2*i + 1 for i in range(n)), for natural-number input.
def reference : Nat → Nat
  | 0 => 0
  | n + 1 => reference n + (2 * n + 1)

def candidate (n : Nat) := n * n

theorem candidate_eq_reference (n : Nat) : candidate n = reference n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    unfold candidate at *
    simp only [reference, Nat.succ_mul, Nat.mul_succ]
    omega

/-- info: 'candidate_eq_reference' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms candidate_eq_reference

def main (args : List String) : IO Unit := do
  let mode :: inputs := args | throw (IO.userError "expected mode and natural numbers")
  for input in inputs do
    let some n := input.toNat? | throw (IO.userError "expected natural number")
    let answer ← match mode with
      | "reference" => pure (reference n)
      | "candidate" => pure (candidate n)
      | "mutant" => pure (if n == 0 then 1 else candidate n)
      | _ => throw (IO.userError "unknown mode")
    IO.println answer
