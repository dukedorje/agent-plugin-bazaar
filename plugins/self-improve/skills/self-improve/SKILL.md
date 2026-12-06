---
name: self-improve
description: Run a verified improvement loop on any measurable property of any project — latency, throughput, memory, size, build or test time, cost, energy — in either direction. Profile to pick the target; change one thing, or search a parameter space (flags, sizes, thread counts, which features to skip) for the best values; show with real runs, a mutation check and a Lean proof that behavior is preserved; beat a paired benchmark gate above the measured noise floor; promote only on a pass; chart every result. Use this whenever the user asks to optimize, speed up, shrink, tune, find the best setting or configuration, "improve something measurable", run "the loop" or "another loop", prove an optimization is safe or equivalent, benchmark a candidate against a baseline, price the cost of a required change, or decide whether a change should become the default, even if they never mention Lean, proofs, search, or verification.
---

# Self-improve: a verified improvement loop

An optimization is only worth keeping if two things are true: the system still does what it
did, and it is measurably better. This loop makes both claims checkable and leaves evidence
a reviewer can re-run. It works in any repository and for any metric you can measure by
running something.

A pass is one of three shapes:

| Shape | Use when | Benchmark tool |
| --- | --- | --- |
| **Change** | one concrete candidate (a rewrite, a new encoding, a different layout) | `paired_gate.py` |
| **Search** | the candidate is a value: a flag, a size, a count, a set of things to skip or enable | `search.py` to rank, then `paired_gate.py` on the winner |
| **Cost check** | a required addition (a safety check, an agent, logging) whose price must stay under a limit | `paired_gate.py` with `max_regression_percent` |

Every shape runs the same stages:

| Stage | Question it answers |
| --- | --- |
| attribution | Where does the time (or memory, or bytes) actually go? |
| differential | Do reference and candidate behave the same on real runs? |
| mutation | Would the checker have caught a difference? |
| proof | What does equality of the observation guarantee, for all inputs? |
| benchmark | Is the candidate better by more than this host's noise? |
| promote | Make the candidate the default, only after everything passed. |

The bundled tools live in `scripts/` next to this file; resolve paths relative to this
skill's directory. `run.py` executes the stages from a JSON manifest and writes one JSON
report, `paired_gate.py` is the benchmark, `search.py` searches a space, and `chart.py`
draws either. They need only Python 3.9+ and, for the proof stage, Lean (via `elan`). If
the repository already has its own runner and adapters, extend those instead.

## 1. Define the objective

Before touching anything, write down:

- **The metric:** what is measured, its unit, and whether lower or higher is better. Wall
  time of a command is the default; any number a program prints works
  (`--metric-regex 'p99_ms=([\d.]+)'`).
- **The guards:** at least one other metric that must not get worse beyond a limit
  (memory, binary size, total run time, error rate). A win on one number must not hide a
  loss on another.
- **How one sample is taken:** one command that runs the workload once and exits. Give
  it a timeout. If the system is a server, the command starts it, drives load, prints the
  metric and stops it.

`references/metrics.md` has worked definitions for common targets (request latency,
throughput, build time, bundle size, startup, memory, test-suite time, cloud cost) and how
to make each one measurable and repeatable.

## 2. Choose the target by measuring, not guessing

Profile the reference first and split the metric into phases. Rank candidates by the share
of the budget they attack. The largest phase is usually not the one you would have guessed,
and a candidate aimed at a 3% phase cannot produce a result that clears the noise floor.

Record the profile as the report's `attribution` stage. It is the answer to "why this
candidate" for anyone reading the evidence later. Quick exploratory runs are fine here;
say in the write-up that they happened.

## 3. Fix the claim before measuring

Write down three things before the recorded run:

- **The observable.** What "behaves the same" means: output bytes, response bodies, a file
  tree listing, return values and errors. Name what is deliberately outside it (timestamps,
  log noise, ordering that is allowed to vary).
- **The reference.** Pin it by digest or revision. If the workload itself has to change,
  re-pin the baseline as an explicit, stated step. Refuse a reference that does not match
  the pin.
- **The gate.** Put it in the manifest's `gate` object, not in adapter code, so the
  threshold is reviewed with the target and copied into the report. Typical:
  `{"rounds": 18, "min_wins": 14, "min_gain_percent": 5, "guards": {...}}`.

If you set the gate after seeing exploratory numbers, the gate is not blind. That is
acceptable, but report it in plain words, including what the exploration showed.

## 4. When the candidate is a value, search the space

Many improvements are not one change but a setting: a buffer size, a compression level, a
thread count, a set of features or startup steps to skip. Searching by hand invites
stopping at the first good-looking number. Instead:

1. **Describe the space** in a `space.json`: the reference command, a candidate command
   template with `{name}` fields, and each parameter's values (a list, a range, or a
   `subset` of items to include). See `references/search.md` for the format.
2. **Give every candidate a behavior check.** A cheap command that fails when the output
   differs from the reference. Values that change behavior are rejected before timing and
   listed in the results. This is the differential stage, run per candidate.
3. **Pick a strategy:** `halving` enumerates every combination and drops the worst half
   after each block of rounds; `coordinate` tunes one parameter at a time for spaces too
   big to enumerate; `greedy-subset` scores each item alone, then adds items in order of
   their gain while each still beats the noise floor.
4. **Treat the ranking as a shortlist, not a result.** The best of many noisy candidates
   looks better than it is. Run the winner through the whole loop — differential corpus,
   mutation, proof, and `paired_gate.py` in a fresh run — and report only that run's
   figure.
5. **Use the space for the mutation stage.** A value the check rejected is a ready-made
   known-bad candidate; require the checker to reject it in a real run.
6. **Prove over the family when you can.** If the parameter only changes how the work is
   done (a chunk size, a batch size), a Lean theorem `∀ k, candidate k input = reference
   input` covers every value in the space at once, including ones never run.

`assets/search-example/` is runnable: a toy program with a chunk-size knob and four
skippable steps, one of which changes the output and must be rejected.

## 5. Differential: real runs over a workload corpus

Run reference and candidate for real and compare the observable with the checker.

- Use several workloads, not one happy path. Cover ordinary output, file writes, ordering,
  a nonzero exit, and a crash or signal. A corpus program that prints a digest of
  everything it can see (every file's type, mode, owner, hash) is a strong whole-system
  comparison.
- Keep workload output deterministic: print order and results, not durations or addresses.
- Check side effects the claim covers (for example, that an input file's digest is
  unchanged after runs that write).
- Keep the output of every benchmark run and check all of them too. Those runs happen
  anyway, and they multiply the evidence for free.

## 6. Mutation: prove the checker can fail

A checker that always says "equal" passes every differential. Feed it a known-bad candidate
and require the specific rejection:

- a recorded output with one byte changed, and
- where possible, a real run of a deliberately broken artifact or a parameter value known
  to change behavior, so the whole path from artifact to verdict is exercised.

A missing tool or a crash counts as a failed mutation stage, not a detected mutation.

## 7. Proof: state exactly what it covers

Write the checker in Lean so the code that compares the runs is the code the theorem is
about. Compile with `-DwarningAsError=true` and guard each theorem's axiom list with
`#guard_msgs in #print axioms`, so a `sorry` or an unexpected axiom fails the stage.
Useful theorem shapes are in `references/lean-patterns.md`, with working files in `assets/`.

Be honest about the proof's weight. "Accepted pairs agree on anything computed from the
observation" is nearly a restatement of equality; in that case the evidence sits on the
differential stage, and the write-up should say so. The proof carries real weight when the
candidate changes logic (a rewritten function, parser, packer) or is a family of values,
where a `∀` theorem covers cases no corpus reaches. Say what links the proved definitions
to the code that runs in production, and what evidence that link has.

If Lean cannot be installed in the environment, the proof stage fails. Report the pass as
unverified; do not substitute a weaker check under the same name.

Lean's standard library changes between releases. When an API is missing, look it up or
try it; do not guess. Pin the toolchain version in the manifest.

## 8. Benchmark: interleave, measure the noise, guard other metrics

Machines drift. In one project the same reference measured 540 ms and later 195 ms, and an
apparent 2× win from CPU pinning disappeared once runs were interleaved. So:

- **Interleave.** Each round runs reference, reference, candidate in a balanced shuffled
  order. `paired_gate.py` does this; `search.py` does the same across many candidates.
- **Noise floor.** The two reference runs of each round give the spread of "no change".
  The candidate's median paired improvement must reach the larger of the gate's
  `min_gain_percent` and twice the median absolute reference-vs-reference difference.
- **Wins.** Require most pairs to win, so one fast outlier cannot carry the median.
- **Guards.** Put them in the gate: `"guards": {"rss_kb": {"regex": "rss=(\\d+)",
  "max_regression_percent": 5}}`; `wall_ms` with no regex is each run's wall time.
- **Cost checks.** For a required addition, gate on `max_regression_percent` instead of a
  minimum gain, and still run every other stage. Report the cost as a range if the noise
  floor is larger than the measured cost.
- **Direction.** `--direction higher` for throughput, hit rate, or anything where more is
  better. Improvements are always reported as positive-is-better.
- **Compare within a run only.** Do not chain percentages or subtract medians across runs
  made at different times.
- Put a timeout on every run. A failing variant can hang or loop forever.

Benchmark the exact artifacts the differential checked.

## 9. Promote through the runner, then re-check old decisions

Make "the default" a small tracked file that the `promote` command rewrites, and run it
with `run.py --promote`, which reaches that stage only if every earlier stage passed. Do
not edit the default by hand before the gate has run.

A promotion changes the baseline every earlier verdict was measured against. Re-run the
other targets with `--benchmark` and keep the reports. Earlier rejections sometimes
reverse and earlier wins sometimes shrink. After a promotion, a searched parameter's best
value may also move; re-run the search when the system around it changed.

## 10. Report, and always show the chart

After every pass, accepted or rejected:

1. Draw the chart: `chart.py REPORT.json OUT.html` for a gated run, and
   `chart.py --search RESULTS.json OUT.html` for a search. Show it inline if the
   environment can render HTML; otherwise give the path.
2. Lead the summary with the decision and the paired result (wins, median improvement,
   noise floor), then the before and after medians from that one run.
3. State what the evidence covers and what it does not: workloads run, what the observable
   ignores, behavior differences outside the claim, whether the gate was blind, and for a
   search, how many candidates were screened and which the check rejected.
4. Report failures plainly. A rejected candidate with a clean report is a successful loop.
5. If the project keeps headline numbers (a README stats section), update them from the
   recorded run.

Then name the next largest phase from the candidate's own profile. That is the next loop.

## Using the bundled tools

Manifest (paths are relative to the manifest's directory; each command is an argv array,
so wrap pipelines in a small adapter script):

```json
{
  "version": 1,
  "target": "short-name-for-this-comparison",
  "claim": "One or two sentences: what is equal, and what promotion requires.",
  "gate": {"rounds": 18, "min_wins": 14, "min_gain_percent": 5,
           "guards": {"wall_ms": {"max_regression_percent": 10}}},
  "commands": {
    "prepare": ["python3", "adapter.py", "prepare"],
    "attribution": ["python3", "adapter.py", "attribution"],
    "differential": ["python3", "adapter.py", "differential"],
    "mutation": ["python3", "adapter.py", "mutation"],
    "proof": ["lean", "+leanprover/lean4:v4.35.0", "-DwarningAsError=true", "Check.lean"],
    "benchmark": ["python3", "adapter.py", "benchmark"],
    "promote": ["python3", "adapter.py", "promote"]
  }
}
```

`differential`, `mutation`, and `proof` are required; the rest are optional. Stages share a
fresh temporary directory in `VERIFY_WORK` and receive the gate as JSON in `VERIFY_GATE`.

```sh
S=<this skill's directory>/scripts
python3 $S/run.py target.json --attribute --benchmark > report.json   # evidence only
python3 $S/run.py target.json --attribute --promote > report.json     # and promote on a pass
python3 $S/chart.py report.json report.html

python3 $S/paired_gate.py --reference './run-old.sh' --candidate './run-new.sh' \
  --names old new --label 'request latency'
python3 $S/paired_gate.py --reference CMD --candidate CMD --direction higher \
  --metric-regex 'req_per_s=([\d.]+)' --unit req/s --label throughput

python3 $S/search.py space.json --out results.json
python3 $S/chart.py --search results.json results.html
```

For a custom benchmark, print the same sample lines
(`<round> <ref-a|ref-b|cand> <name>: <value> <unit>`) and summary lines and `chart.py`
will still read the report.

Starting points to copy:

- `assets/example/`: a Python function, its Lean port, a `∀ n` equivalence theorem, and a
  rejected wrong rewrite.
- `assets/search-example/`: a parameter search with a behavior check and a rejected value.
- `references/case-studies.md`: five real passes, including a rejection and a cost check,
  with what each taught.
