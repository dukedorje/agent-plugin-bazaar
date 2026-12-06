# Searching a parameter space

`scripts/search.py` ranks the values of one or more parameters by a metric. It is the
benchmark-side half of a search pass. The other half is the usual loop run on the winner.

## Contents

1. The space file
2. Strategies and budgets
3. The behavior check
4. Reading the results
5. Confirming the winner
6. Pitfalls

## 1. The space file

```json
{
  "reference": "./bench.sh",
  "candidate": "./bench.sh --level {level} --threads {threads}",
  "check": "./same-output.sh --level {level} --threads {threads}",
  "params": {
    "level":   [1, 3, 6, 9],
    "threads": {"range": [1, 8], "step": 1}
  },
  "metric": {"regex": "elapsed_ms=([\\d.]+)", "unit": "ms", "direction": "lower",
             "label": "compress 1 GB"},
  "strategy": "halving",
  "budget": {"rounds": 3, "max_rounds": 9, "keep": 0.5, "max_candidates": 64,
             "timeout_s": 120}
}
```

- Every command runs in a shell from the current directory, so run `search.py` from the
  directory the space file's commands expect.
- `reference` is the current default. It runs twice in every round.
- `candidate` is a template. Each `{name}` is replaced by the parameter's value, shell
  quoted. A subset value is joined with its `join` string (default `,`).
- Parameter values:
  - a list: `[1, 3, 6, 9]` or `["lz4", "zstd"]`;
  - a range: `{"range": [low, high], "step": s}`, inclusive;
  - a subset: `{"subset": ["a", "b", "c"], "join": ","}`, meaning which items to include.
    Every subset of n items is 2ⁿ candidates, so use `greedy-subset` beyond about 6 items.
- `metric.regex` reads the metric from the command's stdout. With no regex, the metric is
  wall time in milliseconds. `direction` is `lower` or `higher`.

The reference must be one of the candidate values, or equal to running the candidate
with the default values. Otherwise "improvement" mixes the parameter's effect with
whatever else differs between the two commands.

## 2. Strategies and budgets

| Strategy | Candidates | Cost | Use when |
| --- | --- | --- | --- |
| `halving` | every combination | the most | a few parameters, a few values each (≤ `max_candidates`) |
| `coordinate` | one parameter at a time, others at their current best | the sum, not the product | many parameters that act mostly independently |
| `greedy-subset` | each item alone, then a growing set | about 2n | choosing which of n features, steps or flags to skip or enable |

`budget.rounds` is how many interleaved rounds run between cuts. `max_rounds` caps the
total per stage. `keep` is the fraction kept after each cut. Each round costs
`2 + candidates` runs, so estimate before starting: 16 candidates, 9 rounds and 2 s per
run is about 5 minutes.

`coordinate` can miss interactions: two settings that only help together. If the domain
suggests one (thread count and batch size, for example), search those two jointly with
`halving` and the rest by coordinate.

`greedy-subset` keeps an item only if the running set improves by more than the noise
floor. Items whose solo effect is within noise are dropped even if harmless, which keeps
the promoted change as small as the evidence supports.

## 3. The behavior check

`check` runs once per candidate before it is timed. A nonzero exit rejects the candidate,
and the results list it under `rejected_by_check`. Make it compare against the reference's
output, not just "did it exit 0":

```sh
#!/bin/sh
# same-output.sh: candidate output must equal the reference's
want="$(./tool < corpus/input)"
got="$(./tool "$@" < corpus/input)"
[ "$want" = "$got" ]
```

Keep it fast: it is a filter, not the full differential. The winner still runs the whole
corpus. A candidate that fails or times out during timing is also disqualified.

## 4. Reading the results

The console prints the noise floor and the top ten candidates with their median paired
improvement and sample count, marking those within noise. `--out results.json` keeps:

- `ranking`: every candidate, its median improvement and every per-round sample;
- `rejected_by_check`: the values that changed behavior;
- `noise_floor_percent`: twice the median absolute reference-vs-reference difference;
- `winner`: the best candidate above the noise floor and its rendered command, or `null`.

Draw it with `chart.py --search results.json results.html`.

## 5. Confirming the winner

The winner's screened improvement is biased upward: when many candidates are measured with
noise, the top one is partly the luckiest. Never quote it as the result. Instead:

1. Write a manifest whose candidate is the winner's command.
2. Run the full differential corpus and the mutation stage. A value the check rejected is a
   ready-made mutation: a real run with it must be rejected.
3. Prove what you can. For a parameter that changes how work is done but not what is
   computed, prove `∀ k, candidate k x = reference x` in Lean; it covers every value at once.
4. Run `paired_gate.py` in a fresh run with a gate set before seeing that run.
5. Report that run's paired improvement, and say how many candidates were screened.

## 6. Pitfalls

- **Search on the same workload you ship.** A value tuned on a toy input can be wrong for
  real data. Use the representative workload, or several and rank by the worst.
- **Watch the guards during the search, not only after.** If a fast setting doubles memory,
  add the memory regex as the metric of a second search, or reject it at confirmation.
- **Small differences between top candidates are noise.** If the top three are within the
  noise floor of each other, prefer the simplest or most conventional value.
- **Re-search after the system changes.** A promotion elsewhere can move the optimum.
