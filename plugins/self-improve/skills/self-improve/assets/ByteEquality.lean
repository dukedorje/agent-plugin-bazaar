/- The observation starts at the uncompressed newc stream. Both arguments
   to the checker are actual files produced by the comparison procedure. -/
def sameArchive (reference candidate : ByteArray) : Bool :=
  decide (reference = candidate)

theorem sameArchive_iff (reference candidate : ByteArray) :
    sameArchive reference candidate = true ↔ reference = candidate := by
  simp [sameArchive]

theorem acceptedArchive_preserves (observe : ByteArray → α)
    (reference candidate : ByteArray) (h : sameArchive reference candidate = true) :
    observe candidate = observe reference := by
  rw [(sameArchive_iff _ _).mp h]

def main (args : List String) : IO UInt32 := do
  let [reference, candidate] := args | throw (IO.userError "expected two decoded archive paths")
  let a ← IO.FS.readBinFile reference
  let b ← IO.FS.readBinFile candidate
  if sameArchive a b then
    IO.println s!"equal: {a.size} archive bytes"
    return 0
  IO.eprintln "archive bytes differ"
  return 1

/-- info: 'acceptedArchive_preserves' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms acceptedArchive_preserves
/-- info: 'sameArchive_iff' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in
#print axioms sameArchive_iff
