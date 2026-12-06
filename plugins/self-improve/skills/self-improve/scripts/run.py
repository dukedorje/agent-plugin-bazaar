"""Run trusted project adapters and emit one JSON evidence report on stdout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

STAGES = ("prepare", "attribution", "differential", "mutation", "proof", "benchmark", "promote")
OPTIONAL = {"attribution": "attribute", "benchmark": "benchmark", "promote": "promote"}
REQUIRED = {"differential", "mutation", "proof"}


def revision(directory):
    """The checkout the evidence came from, when the target lives in a git repository."""
    try:
        run = subprocess.run(["git", "describe", "--always", "--dirty"], cwd=directory,
                             capture_output=True, text=True, check=False)
    except OSError:
        return None
    return run.stdout.strip() or None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--attribute", action="store_true",
                        help="first measure where the reference spends its time")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--promote", action="store_true",
                        help="after every other stage passes, including the benchmark, "
                             "run the target's promote command")
    args = parser.parse_args()
    path = args.manifest.resolve()
    config = json.loads(path.read_text())
    commands = config["commands"]
    if config["version"] != 1 or not REQUIRED <= commands.keys() <= set(STAGES):
        parser.error("expected version 1 with differential, mutation and proof commands")
    if args.promote:
        args.benchmark = "benchmark" in commands
    for stage, flag in OPTIONAL.items():
        if getattr(args, flag) and stage not in commands:
            parser.error(f"target has no {stage} command")
    for name, argv in commands.items():
        if not isinstance(argv, list) or not argv or not all(isinstance(v, str) for v in argv):
            parser.error(f"{name} must be a nonempty argv array of strings")

    report = {"target": config["target"], "claim": config["claim"],
              "manifest_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "revision": revision(path.parent), "gate": config.get("gate"), "checks": []}
    env = dict(os.environ, VERIFY_GATE=json.dumps(config.get("gate") or {}))
    with tempfile.TemporaryDirectory(prefix="verified-opt-") as work:
        for name in STAGES:
            if name not in commands or (name in OPTIONAL and not getattr(args, OPTIONAL[name])):
                continue
            argv = commands[name]
            print(f"Running {name}", file=sys.stderr, flush=True)
            start = time.monotonic()
            try:
                run = subprocess.run(argv, cwd=path.parent, env=dict(env, VERIFY_WORK=work),
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, errors="replace", check=False)
                code, output = run.returncode, run.stdout
            except OSError as error:
                code, output = 127, str(error)
            report["checks"].append({"stage": name, "argv": argv, "exit": code,
                                     "seconds": round(time.monotonic() - start, 3),
                                     "output": output.rstrip()})
            if code:
                print(output, file=sys.stderr)
                break
    report["passed"] = all(check["exit"] == 0 for check in report["checks"])
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
