#!/usr/bin/env python3
"""Focused verify: verbs exist, frontmatter matches, Grok links resolve."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
SKILLS = PLUGIN / "skills"
REFS = PLUGIN / "references"
AGENTS = PLUGIN.parents[1] / ".agents" / "skills"
VERBS = ("intend", "steer", "change", "advise", "act", "demo", "fold", "brief", "debrief", "map", "status", "ready", "run")
EXTRA = ("consult", "setup", "orchestrate", "break", "shape")
REQUIRED_REFS = (
    "shared.md",
    "intend-dag.md",
    "change-templates.md",
    "act-io.md",
    "fold-steps.md",
    "harness.md",
    "ladder.json",
    "glossary.md",
    "transitions.json",
    "jev-next.md",
    "jev-residue.md",
    "transition-log.md",
)

FM = re.compile(r"^---\n(.*?)\n---", re.S)


def name_from(text: str) -> str | None:
    m = FM.match(text)
    if not m:
        return None
    for line in m.group(1).splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return None


def main() -> int:
    errors: list[str] = []
    for ref in REQUIRED_REFS:
        if not (REFS / ref).is_file():
            errors.append(f"missing references/{ref}")
    for verb in VERBS:
        skill = SKILLS / verb / "SKILL.md"
        if not skill.is_file():
            errors.append(f"missing {skill.relative_to(PLUGIN.parent.parent)}")
            continue
        text = skill.read_text(encoding="utf-8")
        got = name_from(text)
        if got != verb:
            errors.append(f"{skill.name}: name {got!r} != {verb!r}")
        if "description:" not in text[:800]:
            errors.append(f"{verb}: missing description")
        link = AGENTS / verb
        if not link.exists():
            errors.append(f".agents/skills/{verb} missing")
        elif link.resolve() != skill.parent.resolve():
            errors.append(
                f".agents/skills/{verb} -> {link.resolve()} "
                f"!= {skill.parent.resolve()}"
            )
    for extra in EXTRA:
        skill = SKILLS / extra / "SKILL.md"
        if not skill.is_file():
            errors.append(f"missing {skill.relative_to(PLUGIN.parent.parent)}")
            continue
        text = skill.read_text(encoding="utf-8")
        got = name_from(text)
        if got != extra:
            errors.append(f"{skill.name}: name {got!r} != {extra!r}")
        link = AGENTS / extra
        if not link.exists():
            errors.append(f".agents/skills/{extra} missing")
        elif link.resolve() != skill.parent.resolve():
            errors.append(
                f".agents/skills/{extra} -> {link.resolve()} "
                f"!= {skill.parent.resolve()}"
            )
    cli = shutil.which("skills")
    if cli:
        listed = subprocess.run(
            [cli, "add", str(SKILLS.parent), "--list", "-y"],
            check=False,
            capture_output=True,
            text=True,
        )
        text = listed.stdout + listed.stderr
        for verb in (*VERBS, *EXTRA):
            if not re.search(rf"(?:^|[^A-Za-z0-9_-]){re.escape(verb)}(?:[^A-Za-z0-9_-]|$)", text):
                errors.append(f"skills add --list missed {verb}")
    if errors:
        for e in errors:
            print(e)
        print(f"FAIL {len(errors)}")
        return 1
    print(f"pass {len(VERBS)} verbs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
