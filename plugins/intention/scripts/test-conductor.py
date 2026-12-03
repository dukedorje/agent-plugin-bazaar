#!/usr/bin/env python3
"""Focused verify for conductor.py. No live beads required."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONDUCTOR = HERE / "conductor.py"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from advise_status import last_advise_verdict, needs_advise  # noqa: E402

CAMPAIGN = "campaign-a"


def run(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CONDUCTOR), *args],
        cwd=cwd,
        text=True,
        capture_output=True,
    )


def expect(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def schedule_args(
    root: Path,
    command: str,
    inventory: Path,
    *,
    campaign: str = CAMPAIGN,
) -> list[str]:
    return [
        "--repo",
        str(root),
        command,
        "--campaign",
        campaign,
        "--inventory",
        str(inventory),
        "--leases-dir",
        str(root / "leases"),
    ]


def write_lease(
    root: Path,
    node_id: str,
    paths: list[str],
    *,
    campaign: str | None = CAMPAIGN,
    status: str = "held",
) -> Path:
    dest = root / "leases" / f"{node_id}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "node_id": node_id,
        "holder": "test",
        "paths": paths,
        "status": status,
    }
    if campaign is not None:
        data["campaign_id"] = campaign
    dest.write_text(json.dumps(data), encoding="utf-8")
    return dest


def test_ready() -> None:
    inv = {
        "nodes": [
            {"id": "a", "status": "in_progress", "deps": [], "paths": ["src/a.py"]},
            {"id": "b", "status": "open", "deps": [], "paths": ["src/a.py", "src/a.py.bak"]},
            {"id": "c", "status": "open", "deps": [], "paths": ["docs/x.md"]},
            {"id": "d", "status": "open", "deps": ["missing"], "paths": ["docs/y.md"]},
            {"id": "e", "status": "closed", "deps": [], "paths": []},
            {"id": "f", "status": "open", "deps": ["e"], "paths": []},
            {"id": "g", "status": "parked", "deps": [], "paths": ["docs/z.md"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        write_lease(root, "a", ["src/a.py"])
        proc = run(schedule_args(root, "ready", path) + ["--max-inflight", "8"])
        expect(proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        disp = {row["id"] for row in data["dispatchable"]}
        deferred = {row["id"] for row in data["deferred"]}
        blocked = {row["id"] for row in data["blocked"]}
        expect(disp == {"c"}, f"dispatchable={disp} stdout={proc.stdout}")
        expect(deferred == {"b", "f"}, f"deferred={deferred}")
        expect(blocked == {"d"}, f"blocked={blocked}")
        expect({row["id"] for row in data["in_flight"]} == {"a"}, data)
        expect({row["id"] for row in data["parked"]} == {"g"}, data)


def test_implicated() -> None:
    inv = {
        "nodes": [
            {"id": "root", "status": "open", "deps": [], "paths": ["a"]},
            {"id": "child", "status": "open", "deps": ["root"], "paths": ["b"]},
            {"id": "other", "status": "open", "deps": [], "paths": ["c"]},
            {"id": "done", "status": "closed", "deps": ["root"], "paths": ["d"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        proc = run(["implicated", "--node", "root", "--inventory", str(path)])
        expect(proc.returncode == 0, proc.stderr)
        got = set(json.loads(proc.stdout)["implicated"])
        expect(got == {"root", "child"}, got)


def test_lint() -> None:
    with tempfile.TemporaryDirectory() as td:
        bad = Path(td) / "bad.json"
        bad.write_text(
            json.dumps(
                {
                    "goal": "edit",
                    "constraints": {"permission": "write", "paths": ["x"], "do_not": ["commit"]},
                }
            ),
            encoding="utf-8",
        )
        proc = run(["lint-packet", str(bad)])
        expect(proc.returncode != 0, "lint should reject do_not commit")
        prose = Path(td) / "prose.json"
        prose.write_text(
            json.dumps(
                {
                    "goal": "run NO git, the conductor commits",
                    "constraints": {"permission": "write", "paths": ["x"], "do_not": ["push"]},
                }
            ),
            encoding="utf-8",
        )
        proc = run(["lint-packet", str(prose)])
        expect(proc.returncode != 0, "lint should reject exemption prose")
        good = Path(td) / "good.json"
        good.write_text(
            json.dumps(
                {
                    "goal": "implement the node",
                    "constraints": {
                        "permission": "write",
                        "paths": ["x"],
                        "do_not": ["push", "deploy", "git stash", "git reset --hard"],
                    },
                }
            ),
            encoding="utf-8",
        )
        proc = run(["lint-packet", str(good)])
        expect(proc.returncode == 0, proc.stdout + proc.stderr)
        for item in ("git commit", "git add -A"):
            bad.write_text(
                json.dumps({"goal": "edit", "constraints": {"paths": ["x"], "do_not": [item]}}),
                encoding="utf-8",
            )
            proc = run(["lint-packet", str(bad)])
            expect(proc.returncode != 0, f"lint should reject do_not {item!r}")


def test_classify() -> None:
    cases = {
        "pass": "close",
        "baseline-red": "complete",
        "task-red": "repair",
        "infra-red": "retry",
        "blocked": "park",
        "parked": "park",
    }
    with tempfile.TemporaryDirectory() as td:
        for disp, action in cases.items():
            path = Path(td) / f"{disp}.json"
            path.write_text(json.dumps({"disposition": disp, "summary": "x"}), encoding="utf-8")
            proc = run(["classify", str(path)])
            expect(proc.returncode == 0, proc.stderr)
            got = json.loads(proc.stdout)["action"]
            expect(got == action, f"{disp} -> {got} want {action}")


def git(repo: Path, extra: list[str]) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *extra], text=True)


def test_cap_and_take() -> None:
    inv = {
        "nodes": [
            *[
                {
                    "id": f"historical-{i}",
                    "status": "in_progress",
                    "deps": [],
                    "paths": [f"history/{i}.txt"],
                    "holder": "old",
                }
                for i in range(19)
            ],
            {"id": "x", "status": "open", "deps": [], "paths": ["docs/x.md"]},
            {"id": "y", "status": "open", "deps": [], "paths": ["docs/y.md"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        room = run(schedule_args(root, "ready", path) + ["--max-inflight", "2"])
        expect(room.returncode == 0, room.stderr)
        room_data = json.loads(room.stdout)
        expect({r["id"] for r in room_data["dispatchable"]} == {"x", "y"}, room_data)
        expect(room_data["slots"]["in_flight"] == 0, room_data)
        expect(room_data["slots"]["free"] == 2, room_data)

        write_lease(root, "same-campaign-hold", ["src/hold.py"])
        one_slot = run(schedule_args(root, "ready", path) + ["--max-inflight", "2"])
        one_data = json.loads(one_slot.stdout)
        expect(one_data["slots"]["in_flight"] == 1, one_data)
        expect(one_data["slots"]["free"] == 1, one_data)
        expect(len(one_data["dispatchable"]) == 1, one_data)

        wave = run(schedule_args(root, "wave", path) + ["--max-inflight", "2"])
        expect(wave.returncode == 0, wave.stderr)
        expect(len(json.loads(wave.stdout)["wave"]) == 1, wave.stdout)

        first = run(
            schedule_args(root, "take", path)
            + [
                "--node",
                "x",
                "--holder",
                "sonnet-5",
                "--max-inflight",
                "2",
            ]
        )
        expect(first.returncode == 0, first.stderr)
        taken = json.loads(first.stdout)
        expect(taken["taken"] == "x", taken)
        expect(taken["campaign_id"] == CAMPAIGN, taken)
        expect(Path(taken["lease"]).is_file(), taken)
        lease = json.loads(Path(taken["lease"]).read_text(encoding="utf-8"))
        expect(lease["campaign_id"] == CAMPAIGN, lease)

        capped = run(schedule_args(root, "ready", path) + ["--max-inflight", "2"])
        capped_data = json.loads(capped.stdout)
        expect(capped_data["slots"]["free"] == 0, capped_data)
        expect({r["id"] for r in capped_data["capped"]} == {"y"}, capped_data)

        again = run(
            schedule_args(root, "take", path)
            + [
                "--node",
                "x",
                "--holder",
                "opus-5",
                "--max-inflight",
                "2",
            ]
        )
        expect(again.returncode != 0, "second take should fail")
        expect("already taken" in again.stderr, again.stderr)
        rel = run(
            [
                "--repo",
                str(root),
                "release",
                "--node",
                "x",
                "--inventory",
                str(path),
                "--leases-dir",
                str(root / "leases"),
            ]
        )
        expect(rel.returncode == 0, rel.stderr)
        after = json.loads(path.read_text(encoding="utf-8"))
        node = next(n for n in after["nodes"] if n["id"] == "x")
        expect(node["status"] == "open", node)
        restored = run(schedule_args(root, "ready", path) + ["--max-inflight", "2"])
        restored_data = json.loads(restored.stdout)
        expect(restored_data["slots"]["free"] == 1, restored_data)
        expect(len(restored_data["dispatchable"]) == 1, restored_data)


def test_isolate_persist() -> None:
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo"
        repo.mkdir()
        subprocess.check_call(["git", "init", "-q", str(repo)])
        git(repo, ["config", "user.email", "conductor@test"])
        git(repo, ["config", "user.name", "Conductor"])
        (repo / "keep.txt").write_text("keep\n", encoding="utf-8")
        git(repo, ["add", "--", "keep.txt"])
        git(repo, ["commit", "-q", "-m", "init"])

        iso = run(["--repo", str(repo), "isolate", "--node", "nod-demo"])
        expect(iso.returncode == 0, iso.stderr)
        info = json.loads(iso.stdout)
        tree = Path(info["worktree"])
        expect(tree.is_dir(), f"missing worktree {tree}")
        (tree / "keep.txt").write_text("keep\nchanged\n", encoding="utf-8")
        (tree / "noise.txt").write_text("not this\n", encoding="utf-8")

        persist = run(
            [
                "--repo",
                str(repo),
                "persist",
                "--worktree",
                str(tree),
                "--paths",
                "keep.txt",
                "-m",
                "chore: conductor persist",
            ]
        )
        expect(persist.returncode == 0, persist.stderr + persist.stdout)
        body = json.loads(persist.stdout)
        expect(body["paths"] == ["keep.txt"], body)
        stat = git(tree, ["show", "--stat", "--oneline", "HEAD"])
        expect("keep.txt" in stat, stat)
        expect("noise.txt" not in stat, stat)

        reuse = run(["--repo", str(repo), "isolate", "--node", "nod-demo"])
        expect(json.loads(reuse.stdout)["reused"] is True, reuse.stdout)


def _arch_change(root: Path) -> Path:
    change = root / "openspec" / "changes" / "add-arch"
    change.mkdir(parents=True)
    (change / "proposal.md").write_text(
        "# add-arch\n\n> **ACTIVE BUILD**\n\n**Rigor:** architecture\n",
        encoding="utf-8",
    )
    return change


def test_re_advise_numbered_beats_unnumbered() -> None:
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-09-10-re-advise.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-09-10-re-advise-2.md").write_text(
            "> **ADVISE:** accept\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        expect(
            last_advise_verdict(change) == "accept",
            last_advise_verdict(change),
        )
        expect(needs_advise(change) is False, "still needs advise")


def test_re_advise_ten_beats_two() -> None:
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-09-10-re-advise-2.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-09-10-re-advise-10.md").write_text(
            "> **ADVISE:** accept\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        expect(
            last_advise_verdict(change) == "accept",
            last_advise_verdict(change),
        )


def test_advise_sendback_sorts_before_accept() -> None:
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-09-02-advise-sendback.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-09-02-advise.md").write_text(
            "> **ADVISE:** accept\n> **READER:** opus-arch-review\n",
            encoding="utf-8",
        )
        expect(
            last_advise_verdict(change) == "accept",
            last_advise_verdict(change),
        )


def test_blind_take_does_not_mask_accept() -> None:
    """A later note with no ADVISE line is not the verdict."""
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-10-27-advise.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** astra-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-10-27-advise-2.md").write_text(
            "> **ADVISE:** accept\n> **READER:** astra-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-10-27-blind-take.md").write_text(
            "ten lines and no verdict banner\n",
            encoding="utf-8",
        )
        expect(last_advise_verdict(change) == "accept", last_advise_verdict(change))
        expect(needs_advise(change) is False, "blind take masked the accept")


def test_residue_closed_keeps_earlier_accept() -> None:
    """A later all-residue send-back does not throw away an accept."""
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-11-01-advise.md").write_text(
            "> **ADVISE:** accept\n> **READER:** astra-arch-review\n",
            encoding="utf-8",
        )
        (reviews / "2026-11-02-advise.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** astra-arch-review\n"
            "> **RESIDUE:** closed\n",
            encoding="utf-8",
        )
        expect(last_advise_verdict(change) == "send-back", last_advise_verdict(change))
        expect(needs_advise(change) is False, "residue reopened advise")


def test_residue_without_accept_still_needs_advise() -> None:
    with tempfile.TemporaryDirectory() as td:
        change = _arch_change(Path(td))
        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-11-02-advise.md").write_text(
            "> **ADVISE:** send-back\n> **READER:** astra-arch-review\n"
            "> **RESIDUE:** closed\n",
            encoding="utf-8",
        )
        expect(needs_advise(change) is True, "residue invented an accept")


def test_advise_gate() -> None:
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        change = repo / "openspec" / "changes" / "add-arch"
        change.mkdir(parents=True)
        (change / "proposal.md").write_text(
            "# add-arch\n\n> **ACTIVE BUILD**\n\n**Rigor:** architecture\n",
            encoding="utf-8",
        )
        (change / "design.md").write_text("# design\n", encoding="utf-8")
        inv = {
            "nodes": [
                {
                    "id": "impl",
                    "status": "open",
                    "deps": [],
                    "paths": ["src/x.py"],
                    "change_id": "add-arch",
                    "permission": "write",
                },
                {
                    "id": "reader",
                    "status": "open",
                    "deps": [],
                    "paths": ["openspec/changes/add-arch/reviews/"],
                    "change_id": "add-arch",
                    "kind": "advise",
                    "permission": "read",
                },
            ]
        }
        path = repo / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        blocked = run(schedule_args(repo, "ready", path) + ["--max-inflight", "8"])
        expect(blocked.returncode == 0, blocked.stderr)
        data = json.loads(blocked.stdout)
        disp = {r["id"] for r in data["dispatchable"]}
        deferred = {r["id"] for r in data["deferred"]}
        expect(disp == {"reader"}, f"dispatchable={disp} {data}")
        expect(deferred == {"impl"}, f"deferred={deferred} {data}")
        expect(
            any("needs-advise" in r.get("reason", "") for r in data["deferred"]),
            data["deferred"],
        )

        reviews = change / "reviews"
        reviews.mkdir()
        (reviews / "2026-08-16-advise.md").write_text(
            "# advise\n\n> **ADVISE:** accept\n",
            encoding="utf-8",
        )
        still = run(schedule_args(repo, "ready", path) + ["--max-inflight", "8"])
        expect(still.returncode == 0, still.stderr)
        stuck = json.loads(still.stdout)
        expect(
            any("needs-advise" in r.get("reason", "") for r in stuck["deferred"]),
            stuck["deferred"],
        )
        (reviews / "2026-08-16-advise.md").write_text(
            "# advise\n\n> **ADVISE:** accept\n> **READER:** grok-arch-review\n> **SPAWN:** .spawns/x\n",
            encoding="utf-8",
        )
        accepted = run(schedule_args(repo, "ready", path) + ["--max-inflight", "8"])
        expect(accepted.returncode == 0, accepted.stderr)
        after = json.loads(accepted.stdout)
        expect({r["id"] for r in after["dispatchable"]} == {"impl", "reader"}, after)
        expect(after["deferred"] == [], after)


def test_wave_drops_overlapping_dispatchable() -> None:
    inv = {
        "nodes": [
            {"id": "b", "status": "open", "deps": [], "paths": ["docs/x.md"]},
            {"id": "c", "status": "open", "deps": [], "paths": ["docs/x.md", "docs/y.md"]},
            {"id": "d", "status": "open", "deps": [], "paths": ["lib/z.py"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        proc = run(schedule_args(root, "wave", path) + ["--max-inflight", "8"])
        expect(proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        ids = [row["id"] for row in data["wave"]]
        expect(ids == ["b", "d"], f"wave={ids} stdout={proc.stdout}")


def test_wave_pathless_is_wave_of_one() -> None:
    inv = {
        "nodes": [
            {"id": "a", "status": "open", "deps": [], "paths": []},
            {"id": "b", "status": "open", "deps": [], "paths": []},
            {"id": "c", "status": "in_progress", "deps": [], "paths": ["in.py"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        write_lease(root, "c", ["in.py"])
        proc = run(schedule_args(root, "wave", path) + ["--max-inflight", "8"])
        expect(proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        ids = [row["id"] for row in data["wave"]]
        expect(ids == [], f"path-less vs in-flight must not wave={ids} {proc.stdout}")

    inv2 = {
        "nodes": [
            {"id": "a", "status": "open", "deps": [], "paths": []},
            {"id": "b", "status": "open", "deps": [], "paths": []},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv2), encoding="utf-8")
        proc = run(schedule_args(root, "wave", path) + ["--max-inflight", "8"])
        expect(proc.returncode == 0, proc.stderr)
        ids = [row["id"] for row in json.loads(proc.stdout)["wave"]]
        expect(ids == ["a"], f"two path-less → wave of 1, got {ids} {proc.stdout}")


def test_wave_cap_after_disjoint() -> None:
    inv = {
        "nodes": [
            {"id": "a", "status": "open", "deps": [], "paths": ["x"]},
            {"id": "b", "status": "open", "deps": [], "paths": ["x"]},
            {"id": "c", "status": "open", "deps": [], "paths": ["y"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        proc = run(schedule_args(root, "wave", path) + ["--max-inflight", "2"])
        expect(proc.returncode == 0, proc.stderr)
        ids = [row["id"] for row in json.loads(proc.stdout)["wave"]]
        expect(ids == ["a", "c"], f"cap after disjoint want [a,c] got {ids} {proc.stdout}")


def test_unrelated_ready_beads_do_not_fill_campaign_cap() -> None:
    """bazaar-8dj: a campaign node was capped behind unrelated ready beads."""
    root_id = "epic-1"
    inv = {
        "nodes": [
            *[
                {"id": f"unrelated-{i}", "status": "open", "deps": [], "paths": [f"u/{i}.txt"]}
                for i in range(5)
            ],
            {"id": root_id, "status": "open", "deps": ["epic-1.1"], "paths": ["docs/root.md"]},
            {"id": "epic-1.1", "status": "open", "deps": [], "paths": ["src/a.py"], "parent": root_id},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        ready = run(schedule_args(root, "ready", path, campaign=root_id) + ["--max-inflight", "2"])
        expect(ready.returncode == 0, ready.stderr)
        data = json.loads(ready.stdout)
        expect([r["id"] for r in data["dispatchable"]] == ["epic-1.1"], data)
        expect(data["capped"] == [], data)
        expect(len(data["outside"]) == 5, data)
        took = run(
            schedule_args(root, "take", path, campaign=root_id)
            + ["--node", "epic-1.1", "--holder", "sol", "--max-inflight", "2"]
        )
        expect(took.returncode == 0, took.stderr)


def test_take_is_not_refused_behind_listed_siblings() -> None:
    inv = {
        "nodes": [
            {"id": f"n{i}", "status": "open", "deps": [], "paths": [f"src/{i}.py"]}
            for i in range(4)
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        took = run(
            schedule_args(root, "take", path)
            + ["--node", "n3", "--holder", "sol", "--max-inflight", "1"]
        )
        expect(took.returncode == 0, took.stderr)


def test_cross_campaign_and_legacy_collision() -> None:
    inv = {
        "nodes": [
            {"id": "x", "status": "open", "deps": [], "paths": ["shared/x.py"]},
            {"id": "y", "status": "open", "deps": [], "paths": ["docs/y.md"]},
        ]
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "inv.json"
        path.write_text(json.dumps(inv), encoding="utf-8")
        write_lease(root, "other", ["shared/x.py"], campaign="campaign-b")
        proc = run(schedule_args(root, "ready", path) + ["--max-inflight", "1"])
        expect(proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        expect(data["slots"]["in_flight"] == 0, data)
        expect(data["slots"]["free"] == 1, data)
        expect({row["id"] for row in data["deferred"]} == {"x"}, data)
        expect({row["id"] for row in data["dispatchable"]} == {"y"}, data)

        write_lease(root, "legacy-unknown", [], campaign=None)
        blocked = run(schedule_args(root, "ready", path) + ["--max-inflight", "1"])
        expect(blocked.returncode == 0, blocked.stderr)
        blocked_data = json.loads(blocked.stdout)
        expect(blocked_data["slots"]["in_flight"] == 0, blocked_data)
        expect({row["id"] for row in blocked_data["deferred"]} == {"x", "y"}, blocked_data)


def test_concurrent_take_does_not_oversubscribe() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        inventories: list[Path] = []
        for node_id in ("x", "y"):
            path = root / f"{node_id}.json"
            path.write_text(
                json.dumps(
                    {
                        "nodes": [
                            {
                                "id": node_id,
                                "status": "open",
                                "deps": [],
                                "paths": [f"docs/{node_id}.md"],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            inventories.append(path)

        procs = [
            subprocess.Popen(
                [
                    sys.executable,
                    str(CONDUCTOR),
                    *schedule_args(root, "take", inventory),
                    "--node",
                    inventory.stem,
                    "--max-inflight",
                    "1",
                ],
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for inventory in inventories
        ]
        results = [proc.communicate() + (proc.returncode,) for proc in procs]
        expect(
            sorted(result[2] for result in results) == [0, 1],
            f"concurrent takes={results}",
        )
        leases = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in (root / "leases").glob("*.json")
        ]
        expect(len([lease for lease in leases if lease.get("status") == "held"]) == 1, leases)


def main() -> int:
    tests = [
        test_ready,
        test_wave_drops_overlapping_dispatchable,
        test_wave_pathless_is_wave_of_one,
        test_wave_cap_after_disjoint,
        test_cross_campaign_and_legacy_collision,
        test_unrelated_ready_beads_do_not_fill_campaign_cap,
        test_take_is_not_refused_behind_listed_siblings,
        test_concurrent_take_does_not_oversubscribe,
        test_implicated,
        test_lint,
        test_classify,
        test_cap_and_take,
        test_isolate_persist,
        test_re_advise_numbered_beats_unnumbered,
        test_re_advise_ten_beats_two,
        test_advise_sendback_sorts_before_accept,
        test_blind_take_does_not_mask_accept,
        test_residue_closed_keeps_earlier_accept,
        test_residue_without_accept_still_needs_advise,
        test_advise_gate,
    ]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"pass {fn.__name__}")
        except Exception as exc:  # noqa: BLE001 — report each focused case
            failed += 1
            print(f"FAIL {fn.__name__}: {exc}")
    if failed:
        print(f"FAIL {failed}/{len(tests)}")
        return 1
    print(f"pass {len(tests)} tests")
    return 0


if __name__ == "__main__":
    sys.exit(main())
