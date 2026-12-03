---
name: intend
description: >
  Capture an intention, observe the system, orient (load class × blast ×
  lifecycle), and split a DAG of named change-ids. Open groups when work is
  complementary or contested. Use when starting from a goal, "let's build
  this", or when asked to intend / plan work without a sprint factory.
  Also when asked to work out a plan, run it by me, show me first, or
  plan then advise/ask before acting. Default next is steer (decision
  briefing, then menus). --extract-from names beads/epics or a shape
  document to read first.
  Optional gates: --plan --advise --ask --go --autonomous.
user-invocable: true
argument-hint: "[--extract-from <items>] [--plan] [--advise] [--ask] [--go] [--autonomous] <intention>"
---

# intend

Conductor of the loop. You observe, orient, split, and assign. You do not
implement. You do not write a sprint folder.

Load `../../references/shared.md` and `../../references/intend-dag.md`.
Read the citation table in `shared.md` from disk. Do not paste those files.

## Procedure

1. **Observe.** If `--extract-from <items>` is set (usual: bead / epic
   ids, repeatable), read those records first: descriptions, acceptance,
   comments, close reasons, signed results, blocking edges that resolve.
   Report **records of action** and **insight into the intent** they
   imply. Do not dump transcripts. A missing or unreadable item is named
   **unresolved** — do not invent its trail. Then, with or without the
   flag: code that the intention touches. `openspec/specs/` (built).
   `openspec/changes/*/proposal.md` excluding `archive/` and `PARKED`.
   `docs/LEARNINGS.md`. Who is available (human, which harnesses).
   No flag keeps this blank-page observe; the run is not rejected for
   lacking extract-from. Dossier ids wait on `add-intend-extract-dossier`.
   An item may be a **shape** path (`docs/shapes/<slug>.md`, written by
   `shape`). Read the whole file, matrix first. Report its Decided
   statements as constraints, its Direction rows as candidate nodes,
   and its Open rows as questions. The DAG may not contradict a
   Decided statement. An Open row is a steer question or a spike,
   never a build node. The intention cites the shape path
   (`../../references/shape-doc.md`). Do not edit the shape from here.
2. **Orient.** Load class × blast × lifecycle → rigor for the *highest*
   node. If you cannot name the capability, stay here.
3. **Skip?** Restore / typo / pin / comment / test-for-existing → print
   `direct fix` and stop. No DAG, no change.
4. **Split.** Keep blocked descendants provisional: goal, dependencies,
   assumptions, and intended acceptance; defer detailed contracts until their
   dependencies deliver evidence. Do not activate the entire DAG as a
   prerequisite for a campaign. One acceptance surface per node. Landing is `add-<id>`,
   `brief`, or `direct fix`. Edges are real dependencies (B cannot start
   until A committed a usable artifact). Set `density` from
   `docs/contracts/dispatch.md` (capability order is the inverse of
   depth). Blast raises density, never lowers it. Assign with
   `python3 plugins/intention/scripts/ladder.py assign --shape …`
   (known → Sonnet then Terra; implementation/thinking → Sol then Opus;
   plan → Astra then Opus; design → Opus, then Fable). Fable 5.2 drafts
   the initial architecture, and takes the plan consult, only on schema,
   deletion, protocol, or durability (`vary-reader --shape design|plan
   --blast schema`) or when a human names Fable. Effort stays medium.
   `--blast hardest` is the only Fable effort high. The session driver,
   often Grok, may edit that draft.
   Real architecture opens a review-pair. Gating advise uses
   `vary-reader` (`references/reviewers.md`): Astra at medium effort by
   default; Fable at medium effort on those four blasts. Do not rotate.
   Skip the author's vendor. Versions live only in ladder.json.
5. **Group.** Complementary jobs → `weave`. Contested expensive → `fork`
   only under the gates in `shared.md`. `ambiguous` / `sensitive` /
   architecture write → `human-gate`. Members are agents (or groups).
6. **Write** the DAG in the shape in `intend-dag.md`. Chat is enough;
   beads (`bd create --type node`) if they want a tracker. No
   `.beads/`, or `node` rejected as a type → run `setup` first. Title is
   the kebab, not `nod-…`. No `.omc/`. No SHALLs in the DAG.
7. **Spike.** Load `../../references/from-sprint-exec.md`. If this goal
   depends on an unverified hypothesis, record
   `- Spike: <id> <claim> — unverified (<confidence>, <verification>)`
   on that node's description (chat DAG and the bead, when one exists).
   Name it in the decision briefing. Default: leave it; `run` spikes it
   when that node is next. Do not menu when to spike. Only if the
   verdict would change the DAG's shape (which nodes exist, their
   order, an architecture fork) run the morphist `spike` skill now,
   before writing the DAG, and say so in one line.
8. **Stop.** Report ready-set, needs activation, and a **Decision
   briefing** (same section `map` prints). Pin this DAG
   (`map --current <root-id>`). Then apply **After the DAG**. Never
   `fold` from here.

Do not start write work on architecture or instrument nodes until
they are activated (human, or a recorded grant on a prepared
dependency-ready node).

## After the DAG

Default: **steer** (briefing, then menus). `--ask` / “run it by me”
is the same pause with no act. Skip the pause only when they said
`--go`, “don't pause”, or `--autonomous`.

| Gate / phrase | Means |
|---|---|
| (none) | Steer. Briefing + menus. Do not `act`. |
| `--plan` | This skill — the DAG. Default on. Skip only when a current DAG already is the plan and they said not to re-plan. |
| `--advise` | After steer (or skip), `change` then `advise` on architecture / instrument. Do not `act`. |
| `--ask` | Present DAG + briefing. Stop. Wait. Next conversation is `steer`. Do not `act`. |
| `--go` / “don't pause” | Skip steer menus; auto-log remaining forks lean. Not a grant. |
| “activate this set” / “activate what we just intended” | Record **campaign authority** on the root bead (or chat DAG). Then `change` → `advise` until contracts are ready. **Pause** (map + briefing). | 
| “activate this set and run” / “run this whole intention” / a grant followed by “and run” | Same grant, and it implies `--go` for that intention. After contracts are ready, enter `/run` (one node at a time). Parallel lanes are `orchestrate`. Do not pause for another utterance. Explicit `--ask`, `--plan`, `--advise`, `--wait`, `--tidy`, and `--pause-before` still win. |
| `--autonomous` / “I'll review after” | `--go` plus, if a grant is recorded, `/run` (roll). Do not halt for steer. Do not flip PENDING without the grant. Do not check EYES. Review afterwards is `map` / `demo` / `status`. |

Do not treat “run it by me” as `/run` or `/run --wait`. Those act.
`/run` takes one ready node at a time. Parallel lanes are `orchestrate`.
