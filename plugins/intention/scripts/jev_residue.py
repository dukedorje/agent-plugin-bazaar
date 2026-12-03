#!/usr/bin/env python3
"""Jev Choice: is a send-back residue or another read?

The conductor runs this after a send-back. It does not pick the next
slash. jev_next.py must not call it. A missing invariant, an empty box
list, a flat lead, a malformed answer, or an HTTP failure is read-again.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = "jev-1.13.0"
FLAT = 0.05
QUESTION = "residue"

INSTRUCTIONS = (
    "Does any owed box change a rule, a gate order, a durability claim, "
    "or a threat, or does the author dispute a box? "
    "Choose roll-forward only when every box is wording, a pointer, a "
    "fixture name, or an example, and none of those change the stated "
    "invariant, and the author disputes none. "
    "If the invariant is missing, choose read-again."
)

CRITERIA = {
    "roll-forward": (
        "Every owed box is wording, a pointer, a fixture name, or an "
        "example that leaves the stated invariant alone. No box changes "
        "a rule, a gate order, a durability claim, or a threat. The "
        "author disputes none of the boxes."
    ),
    "read-again": (
        "Any box changes a rule, a gate order, a durability claim, or a "
        "threat, or the author disputes a box, or the invariant is missing."
    ),
}

FIXTURES = {
    "residue": {
        "invariant": (
            "One row per group and sequence is written and committed "
            "before any witness signature, and that row is never updated "
            "or deleted."
        ),
        "boxes": [
            "Rename the Status heading so it matches the other ADRs.",
            "Point the archive path at the folded change directory.",
        ],
        "disputed": [],
    },
    "material": {
        "invariant": (
            "One row per group and sequence is written and committed "
            "before any witness signature, and that row is never updated "
            "or deleted."
        ),
        "boxes": [
            "The witness may sign the head before the register row commits.",
        ],
        "disputed": [],
    },
    "disputed": {
        "invariant": (
            "One row per group and sequence is written and committed "
            "before any witness signature, and that row is never updated "
            "or deleted."
        ),
        "boxes": [
            "Point the archive path at the folded change directory.",
        ],
        "disputed": [
            "Point the archive path at the folded change directory.",
        ],
    },
}


def build_state(invariant: str, boxes: list[str], disputed: list[str]) -> str:
    if not invariant.strip():
        raise SystemExit("missing invariant")
    if not boxes or any(not box.strip() for box in boxes):
        raise SystemExit("missing owed boxes")
    lines = ["Invariant:", invariant.strip(), "", "Owed boxes:"]
    lines.extend(f"- {box.strip()}" for box in boxes)
    lines.append("")
    if disputed:
        lines.append("The author disputes these boxes:")
        lines.extend(f"- {box.strip()}" for box in disputed)
    else:
        lines.append("The author disputes none of these boxes.")
    return "\n".join(lines)


def body(invariant: str, boxes: list[str], disputed: list[str]) -> dict:
    return {
        "model": MODEL,
        "state": build_state(invariant, boxes, disputed),
        "questions": {
            QUESTION: {
                "type": "choice",
                "instructions": INSTRUCTIONS,
                "criteria": CRITERIA,
            }
        },
    }


def decide(payload: dict) -> dict:
    """Fail closed. Anything odd is another read."""
    try:
        answer = payload["answers"][QUESTION]
        probabilities = dict(answer["probabilities"])
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)
        peak, top = ranked[0]
        second = ranked[1][1] if len(ranked) > 1 else 0.0
        lead = float(top) - float(second)
        confidence = float(answer["confidence"])
    except (KeyError, IndexError, TypeError, ValueError):
        return {"choice": "read-again", "reason": "malformed", "lead": 0.0, "confidence": 0.0}
    if peak not in CRITERIA or lead < FLAT:
        return {
            "choice": "read-again",
            "reason": "flat" if lead < FLAT else "unknown",
            "lead": lead,
            "confidence": confidence,
            "probabilities": probabilities,
        }
    return {
        "choice": peak,
        "reason": "lead",
        "lead": lead,
        "confidence": confidence,
        "probabilities": probabilities,
    }


def post(document: dict) -> dict:
    key = os.environ.get("TYPESAFE_API_KEY", "")
    if not key:
        raise SystemExit("TYPESAFE_API_KEY is unset")
    request = urllib.request.Request(
        "https://api.typesafe.ai/v1/systemone",
        data=json.dumps(document).encode(),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:500]
        raise SystemExit(f"Jev HTTP {error.code}: {detail}") from error


def self_test() -> int:
    assert decide({})["choice"] == "read-again"
    assert decide({"answers": {}})["reason"] == "malformed"
    flat = decide(
        {
            "answers": {
                "residue": {
                    "confidence": 0.4,
                    "probabilities": {"roll-forward": 0.51, "read-again": 0.49},
                }
            }
        }
    )
    assert flat["choice"] == "read-again" and flat["reason"] == "flat", flat
    clear = decide(
        {
            "answers": {
                "residue": {
                    "confidence": 0.9,
                    "probabilities": {"roll-forward": 0.92, "read-again": 0.08},
                }
            }
        }
    )
    assert clear["choice"] == "roll-forward" and clear["reason"] == "lead", clear
    try:
        build_state("", ["a"], [])
    except SystemExit:
        pass
    else:
        raise SystemExit("empty invariant was accepted")
    residue = body(**FIXTURES["residue"])
    material = body(**FIXTURES["material"])
    disputed = body(**FIXTURES["disputed"])
    assert "disputes none" in residue["state"]
    assert "before the register row commits" in material["state"]
    assert "The author disputes these boxes:" in disputed["state"]
    print("ok")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--invariant", default="")
    parser.add_argument("--box", action="append", default=[])
    parser.add_argument("--disputed", action="append", default=[])
    parser.add_argument("--fixture", choices=sorted(FIXTURES))
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--call", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.fixture:
        fields = FIXTURES[args.fixture]
        invariant, boxes, disputed = fields["invariant"], fields["boxes"], fields["disputed"]
    else:
        invariant, boxes, disputed = args.invariant, args.box, args.disputed
    document = body(invariant, boxes, disputed)
    if not args.call:
        json.dump(document, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0
    try:
        payload = post(document)
    except SystemExit as error:
        decision = {"choice": "read-again", "reason": "http", "detail": str(error)}
        print(f"READ-AGAIN |||read-again||| reason=http")
        if args.out:
            Path(args.out).write_text(json.dumps(decision, indent=2) + "\n", encoding="utf-8")
        return 0
    decision = decide(payload)
    if args.out:
        Path(args.out).write_text(
            json.dumps({"decision": decision, "response": payload}, indent=2) + "\n",
            encoding="utf-8",
        )
    label = "ROLL-FORWARD" if decision["choice"] == "roll-forward" else "READ-AGAIN"
    print(
        f"{label} |||{decision['choice']}||| "
        f"lead={decision['lead']:.2f} reason={decision['reason']} "
        f"confidence={decision['confidence']:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
