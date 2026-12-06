"""Interleaved reference/reference/candidate benchmark with a measured noise floor.

Each round runs the reference twice and the candidate once, in all six orders equally
often (shuffled with seed 0). The spread between the two reference runs is the noise
floor the candidate must clear.

The metric is each command's wall time in milliseconds, or with --metric-regex the first
capture group in the command's stdout. --direction higher is for throughput-like metrics.
A command that exits nonzero, or runs past --timeout, fails the whole run.

Gate keys (JSON, from --gate or the VERIFY_GATE environment variable):
  rounds                    multiple of 6 (default 18)
  min_wins, min_gain_percent  an improvement claim (defaults 14 and 5)
  max_regression_percent    a cost check instead: the candidate may be worse, up to this
                            limit; min_wins and min_gain_percent are then ignored
  guards                    {"name": {"regex": "...", "max_regression_percent": 5,
                                      "direction": "lower"}} other metrics read from the
                            same runs; "wall_ms" with no regex is each run's wall time

usage: paired_gate.py --reference 'CMD' --candidate 'CMD' [--gate JSON] [--label TEXT]
"""
import argparse
import itertools
import json
import os
import random
import re
import statistics
import subprocess
import sys
import time

DEFAULT_GATE = {"rounds": 18, "min_wins": 14, "min_gain_percent": 5}


def run_once(command, timeout):
    """Run a shell command. Return (wall milliseconds, stdout)."""
    start = time.monotonic_ns()
    try:
        run = subprocess.run(command, shell=True, stdout=subprocess.PIPE, text=True,
                             errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        sys.exit(f"command ran past {timeout} s: {command}")
    elapsed = (time.monotonic_ns() - start) / 1e6
    if run.returncode:
        sys.exit(f"command failed with {run.returncode}: {command}")
    return elapsed, run.stdout


def extract(pattern, wall, stdout, command):
    if pattern is None:
        return wall
    match = re.search(pattern, stdout)
    if not match:
        sys.exit(f"pattern {pattern!r} not found in output of: {command}")
    return float(match[1])


def improvement(reference, candidate, direction):
    """Percent by which candidate beats reference; positive is better either way."""
    if direction == "higher":
        return 100 * (candidate - reference) / reference
    return 100 * (reference - candidate) / reference


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--gate", type=json.loads)
    parser.add_argument("--metric-regex")
    parser.add_argument("--direction", choices=("lower", "higher"), default="lower")
    parser.add_argument("--unit", default="ms")
    parser.add_argument("--label", default="wall time")
    parser.add_argument("--names", nargs=2, default=["reference", "candidate"])
    parser.add_argument("--timeout", type=float, default=600, help="seconds per run")
    args = parser.parse_args()
    gate = {**DEFAULT_GATE, **(args.gate or json.loads(os.environ.get("VERIFY_GATE") or "{}"))}
    if gate["rounds"] % 6:
        parser.error("rounds must be a multiple of 6 so every order is used equally")
    guards = gate.get("guards") or {}

    ref_name, cand_name = args.names
    slots = (("ref-a", ref_name, args.reference), ("ref-b", ref_name, args.reference),
             ("cand", cand_name, args.candidate))
    orders = list(itertools.permutations(slots)) * (gate["rounds"] // 6)
    random.Random(0).shuffle(orders)
    better = "higher" if args.direction == "higher" else "lower"
    print(f"Metric: {args.label} ({args.unit}), {better} is better")
    for command in (args.reference, args.candidate):  # one warm-up each
        run_once(command, args.timeout)

    samples = {slot: [] for slot, _, _ in slots}
    guard_samples = {slot: {g: [] for g in guards} for slot, _, _ in slots}
    for i, order in enumerate(orders):
        for slot, name, command in order:
            wall, stdout = run_once(command, args.timeout)
            value = extract(args.metric_regex, wall, stdout, command)
            samples[slot].append(value)
            for g, spec in guards.items():
                guard_samples[slot][g].append(extract(spec.get("regex"), wall, stdout, command))
            print(f"{i + 1} {slot} {name}: {value:.1f} {args.unit}", flush=True)
    for slot, name, _ in slots:
        v = samples[slot]
        print(f"{slot} {name}: median {statistics.median(v):.1f} {args.unit} "
              f"(range {min(v):.1f}–{max(v):.1f})")

    def gains(slot):
        return [improvement(a, b, args.direction) for a, b in zip(samples["ref-a"], samples[slot])]

    same, changed = gains("ref-b"), gains("cand")
    noise = 2 * statistics.median(abs(g) for g in same)
    wins, gain = sum(g > 0 for g in changed), statistics.median(changed)
    print(f"Reference against itself: median paired difference {statistics.median(same):.2f}%, "
          f"noise floor {noise:.2f}% (twice the median absolute difference)")
    if "max_regression_percent" in gate:
        limit = gate["max_regression_percent"]
        print(f"Candidate won {wins}/{len(changed)} pairs (cost check, no minimum); median paired "
              f"improvement {gain:.2f}% (need at least {-limit:.2f}%)")
        failed = gain < -limit
    else:
        required = max(gate["min_gain_percent"], noise)
        print(f"Candidate won {wins}/{len(changed)} pairs (need {gate['min_wins']}); median paired "
              f"improvement {gain:.2f}% (need {required:.2f}%)")
        failed = wins < gate["min_wins"] or gain < required
    for g, spec in guards.items():
        ref = statistics.median(guard_samples["ref-a"][g])
        cand = statistics.median(guard_samples["cand"][g])
        change = -improvement(ref, cand, spec.get("direction", "lower"))
        limit = spec.get("max_regression_percent")
        rule = "recorded only" if limit is None else f"limit {limit}% worse"
        print(f"Guard {g}: reference {ref:.1f}, candidate {cand:.1f}, "
              f"{change:+.1f}% worse ({rule})")
        failed |= limit is not None and change > limit
    if failed:
        sys.exit("Gate rejected candidate")
    print("Gate accepted candidate")


if __name__ == "__main__":
    main()
