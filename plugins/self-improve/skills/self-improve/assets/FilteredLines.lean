/- The observation is the guest program's console output: every serial line
   that is not a kernel log record. The checker's arguments are serial logs
   captured from real boots: one reference, then every candidate to compare. -/
def stampChar (c : Char) : Bool :=
  c.isDigit || c == ' ' || c == '.'

/-- A kernel record starts with a printk timestamp such as `[    0.706381] `. -/
def isKernelRecord (line : String) : Bool :=
  match line.toList with
  | '[' :: rest =>
    match rest.dropWhile stampChar with
    | ']' :: ' ' :: _ => true
    | _ => false
  | _ => false

def programLines (log : List String) : List String :=
  log.filter (fun line => !isKernelRecord line)

def sameProgram (reference candidate : List String) : Bool :=
  decide (programLines reference = programLines candidate)

theorem sameProgram_iff (reference candidate : List String) :
    sameProgram reference candidate = true ↔
      programLines reference = programLines candidate := by
  simp [sameProgram]

/-- Anything computed from the program's lines agrees on an accepted pair. -/
theorem acceptedConsole_preserves (observe : List String → α)
    (reference candidate : List String) (h : sameProgram reference candidate = true) :
    observe (programLines candidate) = observe (programLines reference) := by
  rw [(sameProgram_iff _ _).mp h]

/-- Suppressing any set of kernel records, and nothing else, leaves the
    program's lines unchanged. -/
theorem suppressingKernelRecords_preserves (keep : String → Bool) (log : List String)
    (h : ∀ line, isKernelRecord line = false → keep line = true) :
    programLines (log.filter keep) = programLines log := by
  unfold programLines
  rw [List.filter_filter]
  apply List.filter_congr
  intro line _
  cases hk : isKernelRecord line <;> simp [h, hk]

def readLines (path : String) : IO (List String) := do
  let text ← IO.FS.readFile path
  return (text.splitOn "\n").map (fun line => String.ofList (line.toList.reverse.dropWhile (· == '\r')).reverse)

def main (args : List String) : IO UInt32 := do
  let reference :: candidates := args | throw (IO.userError "expected a reference log")
  if candidates.isEmpty then throw (IO.userError "expected at least one candidate log")
  let a ← readLines reference
  for candidate in candidates do
    let b ← readLines candidate
    if !sameProgram a b then
      IO.eprintln s!"program output differs: {candidate}"
      return 1
  IO.println s!"equal: {(programLines a).length} program lines in {candidates.length} candidate logs"
  return 0

/-- info: 'acceptedConsole_preserves' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms acceptedConsole_preserves
/-- info: 'suppressingKernelRecords_preserves' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms suppressingKernelRecords_preserves
