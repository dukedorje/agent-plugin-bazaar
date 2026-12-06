# self-improve

One skill, `self-improve`, for making a measurable property of any project better
without breaking it: latency, throughput, memory, size, build or test time, cost.

A pass is a **change** (one candidate), a **search** (the best values of a flag, size,
count, or set of things to skip), or a **cost check** (a required addition priced against a
limit). Every pass:

1. profiles the reference to pick the target;
2. compares reference and candidate on real runs over a workload corpus;
3. proves the checker can fail (mutation);
4. states what a Lean proof guarantees;
5. benchmarks with interleaved reference/reference/candidate rounds, so the reference's own
   spread sets the noise floor the candidate must clear, with guard metrics;
6. promotes only after every stage passed, and charts the result.

## Install

```
/plugin install self-improve@agent-plugin-bazaar          # Claude Code
codex plugin add self-improve@agent-plugin-bazaar         # Codex (new thread after)
grok plugin install self-improve --trust                  # Grok
```

Hermes and Prime load it from this checkout's `.agents/skills/`.

## Tools

All in `skills/self-improve/scripts/`, Python 3.9+ with no dependencies:

| Script | Does |
| --- | --- |
| `run.py` | runs a target manifest's stages and writes one JSON evidence report |
| `paired_gate.py` | interleaved benchmark with noise floor, guards, either direction, cost checks |
| `search.py` | ranks a parameter space (`halving`, `coordinate`, `greedy-subset`) with a behavior check per candidate |
| `chart.py` | HTML chart of a report, or of search results with `--search` |

The proof stage needs Lean 4 (via `elan`).

## Origin

Extracted from the bun-microkernel project, where five passes of the loop took a microVM's
launch-to-first-output time from about 540 ms to about 109 ms and priced a required guest
agent. Those passes are the skill's case studies.
