# Defining a metric

A metric is usable when one command takes one sample, prints a number (or is timed), and
exits, with run-to-run noise small next to the gain you hope for. Measure the noise first:
run the reference ten times and look at the spread.

## Contents

1. Common targets
2. Making a sample repeatable
3. Choosing guards
4. The observable for each kind of target

## 1. Common targets

| Target | One sample | Direction | Typical guards |
| --- | --- | --- | --- |
| Startup or boot time | launch, wait for a ready line, exit; time to the line | lower | peak memory, exit code |
| Request latency | start the server, warm it, send N requests, print p50 or p99, stop | lower | error rate, memory |
| Throughput | fixed duration of load, print requests or items per second | higher | p99 latency, CPU |
| Build time | clean build in a fresh checkout or with caches in a fixed state | lower | artifact size |
| Bundle or binary size | build, print the byte count of the artifact | lower | build time, startup |
| Peak memory | run the workload under `/usr/bin/time -v` and print max RSS | lower | wall time |
| Test-suite time | run the suite, time it; require the same pass list | lower | the pass list itself |
| Query time | run a fixed query set against a fixed dataset snapshot | lower | result digests |
| Cloud cost | run a fixed job, read billed units from the provider's API | lower | wall time |
| Energy | read RAPL or a power meter around the workload | lower | wall time |

## 2. Making a sample repeatable

- **Fix the input.** Pin datasets, seeds, and request lists by digest.
- **Fix the state between samples.** Decide whether caches are cold or warm and enforce it
  every time: drop or pre-warm them in the command itself.
- **Warm-up runs.** `paired_gate.py` runs each variant once before measuring. Long-lived
  processes (JIT runtimes, servers) may need a warm-up phase inside the sample command.
- **Isolate the measured interval.** Print the metric from inside the program around the
  part you care about, and read it with `--metric-regex`, so process start-up noise does not
  swamp a small phase.
- **Timeouts everywhere.** A broken variant must fail, not hang.
- **Don't pin your way out of noise.** Pinning CPUs or disabling frequency scaling changes
  what you measure. If you do it, do it for both variants and say so.

## 3. Choosing guards

Ask what the change could plausibly make worse, and guard that:

- speed changes: memory, binary size, error rate;
- size changes: start-up time, run time;
- concurrency changes: tail latency, CPU usage;
- caching changes: memory, staleness (as part of the observable, not a metric).

Give each guard a limit in the gate. A guard with no limit is recorded only; say so.

## 4. The observable for each kind of target

The benchmark says "faster"; the observable says "and still the same". Pick it before
measuring:

| Kind of change | Observable |
| --- | --- |
| Pure computation | output bytes for a corpus of inputs, including edge cases |
| Server | response status, headers that matter, and body digests for a request corpus |
| Build | artifact digest, or the test suite's pass list when bytes legitimately change |
| Data pipeline | output dataset digest, or row-level digests sorted by key |
| System or VM | program console lines plus a whole-filesystem listing with modes and hashes |
| Configuration value | the same as the system it configures, run per candidate as the search's check |

Name what is outside the observable (timestamps, log noise, allowed reordering) in the
claim, so a reviewer can see the boundary.
