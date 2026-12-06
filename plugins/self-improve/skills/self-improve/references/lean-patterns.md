# Lean patterns for the proof stage

Each pattern says what the theorem covers and when it is the right one. Working files are in
`../assets/`. All were checked with Lean 4.35.0 and no Mathlib.

## Contents

1. Byte equality of an artifact
2. Equality of a filtered observation
3. Invariance under suppression
4. Functional equivalence for all inputs
5. Stage hygiene

## 1. Byte equality of an artifact (`assets/ByteEquality.lean`)

Use when the candidate is a different encoding or transport of the same payload
(compression, a different container, a cache).

```lean
def sameArchive (reference candidate : ByteArray) : Bool :=
  decide (reference = candidate)

theorem acceptedArchive_preserves (observe : ByteArray → α)
    (reference candidate : ByteArray) (h : sameArchive reference candidate = true) :
    observe candidate = observe reference := by
  rw [(sameArchive_iff _ _).mp h]
```

Covers: every pure function of the decoded bytes. Does not cover: the decoder that
produced those bytes, I/O, timing. The decode step is trusted, so decode with an
independent tool where you can.

## 2. Equality of a filtered observation (`assets/FilteredLines.lean`)

Use when part of the output is allowed to differ (log noise, timestamps) and the claim is
about the rest.

```lean
def programLines (log : List String) : List String :=
  log.filter (fun line => !isKernelRecord line)

def sameProgram (reference candidate : List String) : Bool :=
  decide (programLines reference = programLines candidate)
```

The filter predicate is the claim's boundary, so review it like a spec. State its blind
spots: a real output line that matches the noise predicate is ignored; noise that lands in
the middle of a real line shows up as a difference.

## 3. Invariance under suppression (same file)

A second theorem that makes the filter's intent precise: removing any set of noise lines,
and nothing else, cannot change the observation.

```lean
theorem suppressingKernelRecords_preserves (keep : String → Bool) (log : List String)
    (h : ∀ line, isKernelRecord line = false → keep line = true) :
    programLines (log.filter keep) = programLines log := by
  unfold programLines
  rw [List.filter_filter]
  apply List.filter_congr
  intro line _
  cases hk : isKernelRecord line <;> simp [h, hk]
```

This is a statement about the model (a log as a list of lines), not about the real
system. It shows the checker cannot be fooled by the kind of change the candidate is
supposed to make.

## 4. Functional equivalence for all inputs (`assets/example/Squares.lean`)

Use when the candidate rewrites logic. This is where the proof does work no test can:
port the reference into Lean, write the candidate in Lean, and prove
`∀ input, candidate input = reference input`.

Two links then need evidence of their own:

- **Original to Lean port.** Compare them on a corpus (ordinary cases, boundaries, past
  failures) in the differential stage, and keep the corpus or its seed. This link is
  sampled, not proved; say so in the claim.
- **Lean candidate to production code.** Best when the Lean code is what runs. Otherwise
  test the correspondence and document it.

## 5. Stage hygiene

- Pin the toolchain: `lean +leanprover/lean4:vX.Y.Z -DwarningAsError=true File.lean`.
- Guard axioms so `sorry` or a stray axiom fails the build:

  ```lean
  /-- info: 'myTheorem' depends on axioms: [propext, Quot.sound] -/
  #guard_msgs in
  #print axioms myTheorem
  ```

  `Classical.choice` often appears through `simp` and `decide` on strings and lists. That
  is a standard axiom; record it in the guard instead of fighting it. `sorryAx` must never
  appear.
- Use the same file as the executable checker (`lean --run File.lean ref cand...`), so the
  definitions in the theorem are the ones that judged the runs.
- Let the checker take one reference and many candidates. Checking every benchmark run
  then costs one Lean start.
- String and list APIs move between Lean releases. If a function is missing, check the
  pinned version's library; converting to `List Char` is a stable fallback.
