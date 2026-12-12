"""Summarize dispatcher-reviewed assignments from bd list --all --limit 0 --json."""

import json
import sys
from collections import Counter, defaultdict


def summarize(issues):
    latest = {}
    for issue in issues:
        for number, line in enumerate((issue.get("notes") or "").splitlines(), 1):
            fields = line.split()
            if fields[:1] != ["DELEGATION"]:
                continue
            if (len(fields) != 6 or fields[4] not in {"accepted", "rejected", "infra"}
                    or not fields[5].isdecimal()):
                raise ValueError(f"Invalid delegation on {issue['id']} notes line {number}")
            _, assignment, model, effort, status, revisions = fields
            latest[issue["id"], assignment, model, effort] = status, int(revisions)

    totals = defaultdict(Counter)
    for (_, _, model, effort), (status, revisions) in latest.items():
        row = totals[model, effort]
        if status == "infra":
            row["infra"] += 1
            continue
        row["reviewed"] += 1
        row["first_pass"] += int(status == "accepted" and revisions == 0)
        row["revisions"] += revisions
    return totals


if __name__ == "__main__":
    print("model\teffort\tfirst_pass/reviewed\trevisions\tinfra")
    for (model, effort), row in sorted(summarize(json.load(sys.stdin)).items()):
        fraction = f"{row['first_pass']}/{row['reviewed']}" if row["reviewed"] else "-"
        print(model, effort, fraction, row["revisions"], row["infra"], sep="\t")
