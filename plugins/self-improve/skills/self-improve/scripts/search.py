"""Search a parameter space for the values that best improve a metric, then hand the
winner to the paired gate.

Screening is cheap and biased: the best of many noisy candidates looks better than it
is (the winner's curse). So this script only ranks. The winner must pass paired_gate.py
in a fresh run, and the full verification loop, before anyone promotes it.

Every round runs the reference twice and each surviving candidate once, in a shuffled
order, so drift hits all of them alike. A candidate's score is the median over rounds of
its improvement against the first reference run of the same round. The two reference
runs give the noise floor.

SPACE.json:
{
  "reference": "CMD",                      the current default
  "candidate": "CMD using {name} fields",  values are shell-quoted when substituted
  "check": "CMD using {name} fields",      optional: run once per candidate before timing;
                                           nonzero means its behavior changed (rejected)
  "params": {
    "level":   [1, 3, 9],                  explicit values
    "threads": {"range": [1, 8], "step": 1},
    "skip":    {"subset": ["a", "b", "c"], "join": ","}   which items to include
  },
  "metric": {"regex": null, "unit": "ms", "direction": "lower", "label": "wall time"},
  "strategy": "halving" | "coordinate" | "greedy-subset",
  "budget": {"rounds": 3, "max_rounds": 9, "keep": 0.5, "max_candidates": 64,
             "timeout_s": 600}
}

Strategies:
  halving        every combination; after each block of `rounds` rounds keep the best
                 `keep` fraction, until one is left or `max_rounds` is reached
  coordinate     one parameter at a time, the others held at their current best; for
                 spaces too large to enumerate
  greedy-subset  for one subset parameter: score each item alone, then add items in order
                 of their solo gain, keeping each only if the running best improves by
                 more than the noise floor

usage: search.py SPACE.json [--out results.json]
"""
import argparse
import itertools
import json
import random
import re
import shlex
import statistics
import subprocess
import sys
import time


def values_of(spec):
    if isinstance(spec, list):
        return spec
    if "range" in spec:
        low, high = spec["range"]
        step = spec.get("step", 1)
        out, v = [], low
        while v <= high:
            out.append(v)
            v += step
        return out
    if "subset" in spec:
        items = spec["subset"]
        return [list(c) for n in range(len(items) + 1) for c in itertools.combinations(items, n)]
    raise SystemExit(f"cannot read parameter spec {spec!r}")


class Space:
    def __init__(self, config):
        self.config = config
        self.params = config["params"]
        metric = config.get("metric") or {}
        self.regex = metric.get("regex")
        self.direction = metric.get("direction", "lower")
        self.unit = metric.get("unit", "ms")
        self.label = metric.get("label", "wall time")
        self.budget = {"rounds": 3, "max_rounds": 9, "keep": 0.5, "max_candidates": 64,
                       "timeout_s": 600, **(config.get("budget") or {})}
        self.checked = {}

    def render(self, template, values):
        fields = {}
        for name, value in values.items():
            spec = self.params[name]
            if isinstance(spec, dict) and "subset" in spec:
                value = spec.get("join", ",").join(map(str, value))
            fields[name] = shlex.quote(str(value))
        return template.format(**fields)

    def key(self, values):
        return json.dumps(values, sort_keys=True)

    def measure(self, command):
        start = time.monotonic_ns()
        try:
            run = subprocess.run(command, shell=True, stdout=subprocess.PIPE, text=True,
                                 errors="replace", timeout=self.budget["timeout_s"])
        except subprocess.TimeoutExpired:
            return None
        if run.returncode:
            return None
        if self.regex is None:
            return (time.monotonic_ns() - start) / 1e6
        match = re.search(self.regex, run.stdout)
        return float(match[1]) if match else None

    def improvement(self, ref, cand):
        if self.direction == "higher":
            return 100 * (cand - ref) / ref
        return 100 * (ref - cand) / ref

    def check(self, values):
        """Run the behavior check once per candidate. True when it passes or there is none."""
        k = self.key(values)
        if k not in self.checked:
            template = self.config.get("check")
            if template is None:
                self.checked[k] = True
            else:
                command = self.render(template, values)
                try:
                    run = subprocess.run(command, shell=True, capture_output=True, text=True,
                                         errors="replace", timeout=self.budget["timeout_s"])
                    ok = run.returncode == 0
                except subprocess.TimeoutExpired:
                    ok = False
                self.checked[k] = ok
                print(f"check {'pass' if ok else 'FAIL'} {k}", flush=True)
        return self.checked[k]

    def screen(self, candidates, rounds, log, rng):
        """Run `rounds` interleaved rounds. Return {key: [paired improvements]}, noise list."""
        gains = {self.key(c): [] for c in candidates}
        noise = []
        for _ in range(rounds):
            slots = [("ref-a", None), ("ref-b", None)] + [("cand", c) for c in candidates]
            rng.shuffle(slots)
            seen = {}
            for slot, values in slots:
                command = self.config["reference"] if values is None else \
                    self.render(self.config["candidate"], values)
                seen[slot if values is None else self.key(values)] = self.measure(command)
            ref = seen["ref-a"]
            if ref is None or seen["ref-b"] is None:
                raise SystemExit("the reference failed or timed out; nothing can be compared")
            noise.append(self.improvement(ref, seen["ref-b"]))
            log.append({"reference": [ref, seen["ref-b"]],
                        "candidates": {k: v for k, v in seen.items() if not k.startswith("ref-")}})
            for k in gains:
                if seen[k] is None:
                    gains[k].append(None)
                else:
                    gains[k].append(self.improvement(ref, seen[k]))
        return gains, noise


def score(samples):
    good = [g for g in samples if g is not None]
    if len(good) < len(samples):
        return float("-inf")  # a run that fails or times out disqualifies the candidate
    return statistics.median(good)


def halving(space, candidates, rng, results):
    budget = space.budget
    alive = [c for c in candidates if space.check(c)]
    totals = {space.key(c): [] for c in alive}
    used = 0
    while alive and used < budget["max_rounds"]:
        n = min(budget["rounds"], budget["max_rounds"] - used)
        gains, noise = space.screen(alive, n, results["rounds"], rng)
        results["noise"].extend(noise)
        used += n
        for k, g in gains.items():
            totals[k].extend(g)
        ranked = sorted(alive, key=lambda c: score(totals[space.key(c)]), reverse=True)
        if len(ranked) == 1:
            break
        alive = ranked[:max(1, int(len(ranked) * budget["keep"]))]
        print(f"after {used} rounds: kept {len(alive)} of {len(ranked)}", flush=True)
    return totals


def coordinate(space, rng, results):
    best = {name: values_of(spec)[0] for name, spec in space.params.items()}
    totals = {}
    for name, spec in space.params.items():
        options = [{**best, name: v} for v in values_of(spec)]
        found = halving(space, options, rng, results)
        totals.update(found)
        ranked = sorted(found, key=lambda k: score(found[k]), reverse=True)
        if ranked:
            best = json.loads(ranked[0])
        print(f"coordinate {name}: best {best[name]!r}", flush=True)
    return totals


def greedy_subset(space, rng, results):
    (name, spec), = space.params.items()
    if not (isinstance(spec, dict) and "subset" in spec):
        raise SystemExit("greedy-subset needs exactly one subset parameter")
    rounds = space.budget["rounds"]
    solo = [{name: [item]} for item in spec["subset"]]
    solo = [c for c in solo if space.check(c)]
    if not solo:
        return {}
    gains, noise = space.screen(solo, rounds, results["rounds"], rng)
    results["noise"].extend(noise)
    totals = dict(gains)
    floor = 2 * statistics.median(abs(g) for g in results["noise"])
    order = sorted(solo, key=lambda c: score(gains[space.key(c)]), reverse=True)
    chosen, best = [], 0.0
    for c in order:
        if score(gains[space.key(c)]) <= 0:
            break
        trial = {name: chosen + c[name]}
        if not space.check(trial):
            continue
        g, noise = space.screen([trial], rounds, results["rounds"], rng)
        results["noise"].extend(noise)
        totals.update(g)
        s = score(g[space.key(trial)])
        print(f"greedy {trial[name]}: {s:.2f}% (running best {best:.2f}%, floor {floor:.2f}%)",
              flush=True)
        if s > best + floor:
            chosen, best = trial[name], s
    totals.setdefault(space.key({name: chosen}), [best])
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("space", type=argparse.FileType())
    parser.add_argument("--out", type=argparse.FileType("w"), default=None)
    args = parser.parse_args()
    space = Space(json.load(args.space))
    rng = random.Random(0)
    strategy = space.config.get("strategy", "halving")
    results = {"strategy": strategy, "metric": {"label": space.label, "unit": space.unit,
                                                "direction": space.direction},
               "rounds": [], "noise": []}
    print(f"Metric: {space.label} ({space.unit}), {space.direction} is better")

    if strategy == "halving":
        names = list(space.params)
        combos = [dict(zip(names, vs)) for vs in
                  itertools.product(*(values_of(space.params[n]) for n in names))]
        if len(combos) > space.budget["max_candidates"]:
            raise SystemExit(f"{len(combos)} combinations exceed max_candidates "
                             f"{space.budget['max_candidates']}; use coordinate or greedy-subset")
        totals = halving(space, combos, rng, results)
    elif strategy == "coordinate":
        totals = coordinate(space, rng, results)
    elif strategy == "greedy-subset":
        totals = greedy_subset(space, rng, results)
    else:
        raise SystemExit(f"unknown strategy {strategy!r}")

    if not results["noise"]:
        raise SystemExit("every candidate was rejected by the check, so nothing was timed. "
                         "Run the check by hand on the reference values; commands run from "
                         "the current directory.")
    noise = 2 * statistics.median(abs(g) for g in results["noise"])
    ranked = sorted(totals.items(), key=lambda kv: score(kv[1]), reverse=True)
    rejected = [k for k, ok in space.checked.items() if not ok]
    results["noise_floor_percent"] = noise
    results["ranking"] = [{"values": json.loads(k), "median_improvement_percent": score(g),
                           "samples": g} for k, g in ranked]
    results["rejected_by_check"] = [json.loads(k) for k in rejected]
    print(f"Noise floor {noise:.2f}% (twice the median absolute reference difference)")
    for row in results["ranking"][:10]:
        s = row["median_improvement_percent"]
        mark = "" if s > noise else "  (within noise)"
        print(f"{s:8.2f}%  n={len(row['samples'])}  {json.dumps(row['values'])}{mark}")
    for values in results["rejected_by_check"]:
        print(f"rejected by check: {json.dumps(values)}")
    if ranked and score(ranked[0][1]) > noise:
        best = json.loads(ranked[0][0])
        results["winner"] = {"values": best,
                             "command": space.render(space.config["candidate"], best)}
        print(f"Winner: {json.dumps(best)}")
        print(f"Confirm in a fresh run: paired_gate.py --reference "
              f"{shlex.quote(space.config['reference'])} --candidate "
              f"{shlex.quote(results['winner']['command'])}")
        print("Its screened gain is biased upward; trust only the paired gate's figure.")
    else:
        results["winner"] = None
        print("No candidate beat the noise floor. Keep the reference.")
    if args.out:
        json.dump(results, args.out, indent=2)


if __name__ == "__main__":
    main()
