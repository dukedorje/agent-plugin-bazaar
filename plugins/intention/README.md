# intention

Default loop from intention to a running system:

`intend` → `steer` → `change` → `advise` → `act` → `demo` → `fold`

Plus `brief` / `debrief` (disposable), `status` / `map` (observe), `run`
(campaign; takes waves when two+ disjoint writes are ready), `orchestrate`
(hand off the whole intention; builders run the lanes), `consult` (second
opinion, no intend node), `break` (attacker's read; does not gate `act`),
`demo` (try a landed act), `shape` (architecture conversation before
there is an intention; ends in `docs/shapes/<slug>.md`). `steer` is the
default next after `intend` (not a `/run` wave; not `/ask`). Every verb
is listed in the [glossary of commands](references/glossary.md). The
between-turn choice is the [Jev prompt](references/jev-next.md). After a
send-back, only the conductor asks [whether it is residue](references/jev-residue.md).
Canonical
skill files live here. In this repo, `.agents/skills/<name>` is a
symlink at each skill so Grok, Hermes, and Prime load the same files
without a plugin install.

## Say this

| You want | Say / run |
|---|---|
| Talk an architecture or a trade-off through before there is a goal to split | `shape` / “let's discuss this as architects” → `docs/shapes/<slug>.md` |
| Build a row of a shape | `intend --extract-from docs/shapes/<slug>.md …` |
| Work out a plan, then show me | “work out a plan then run it by me” or `intend --ask …` (default after intend is already `steer`) |
| Prime yourself after a context switch | `map` (Decision briefing) or `steer` |
| Give architecture / direction on the current DAG | `steer` (briefing, then menus: recommended, skip) |
| Skip the steer pause | `intend --go …` / “don't pause” |
| Activate the set we just intended, scaffold, then pause for me | “activate this set” (grant) — `change`/`advise` until ready, then stop |
| Same, then implement | “activate this set and run” or grant + `/run` |
| Fully autonomous; I'll review afterwards | “activate this set” + `--autonomous` / “I'll review after” → `/run`. EYES stay unchecked. |
| Plan + architecture review, then me | `intend --advise --ask …` |
| Switch which DAG this tab is on | `map --current <epic-or-id>` |
| Lay of *this* DAG (inflight / done / pending) | `map` (uses current) or `map <id>` (peek) |
| What’s on deck (OpenSpec **and** beads) | `status` |
| Honest open pile (unblocked leaves, no empty faces) | `status --queue` |
| I'm confident in the plan; build it all and tell me what you decided | `orchestrate` (builders per lane, decisions in chat, fold, close, debrief) |
| What was decided for me, and how do I undo it | `debrief <root-id>` |
| Keep going while unblocked | `run` (waves internally when two+ disjoint writes are ready) |
| Try a landed act (internal ring) | `demo` / `demo <change-id>` |
| At the desk; halt at first ASK/EYES/PENDING | `run --wait` |
| Morning pile (ASK / EYES / PUNT) | `status` |
| Scaffold + advise, never implement | `run --advise` |
| Cautious: no fold, no leftover beads | `run --no-fold --no-beads` |
| Tidy only | `run --tidy` |
| Fold a landed change (background, Opus 5) | `fold <id>` |
| Second opinion (no change, no act unblock) | `consult` / `consult --who opus,astra` / `consult --panel` |
| Try to break it; find the holes an attacker would use | `break` / `break <change-id>` |
| Dispatch a small task (no intend node) | `oneshot` / `oneshot --who terra` |

`--wait` may still `act` until an elicitation. “Run it by me”
never `act`s — the plan *is* the question.

## Current intention

Which DAG this **tab** is holding. Not the repo’s. Two agents on the
same clone must not share a pin.

```
map --current bazaar-tvm    # pin and print that DAG
map                         # same DAG again
map bazaar-db8              # peek; pin stays tvm
map --current -             # clear → epic index, not every bead
```

After `/intend`, pin the root. Storage is
`~/.intention/sessions/<GROK_SESSION_ID>/current.json` (or
`INTENTION_SESSION` / `--session`). Never `openspec/current` or
`.omc/current`.

Bare `map` with no pin is a one-line **index** of open epics.

## Status

`/status` unions two sources (`/ready` is an alias). An empty OpenSpec
lens is not an empty board.

- **READY / PENDING / ADVISE / PARKED** — OpenSpec. JSON `ready` is
  this list only, so `/run --until empty` does not `act` a bead id.
- **BEADS** — `bd list --ready`. JSON `beads`. Bare `/run`
  already walks it (landing → `change`, leftover task → `intend`).
- **`--queue`** — honest open pile. Unblocked leaves (no umbrella
  epics) + OpenSpec READY, then BLOCKED with waiting-on. No empty
  ASK/EYES/(none) faces. JSON `{queue, blocked, waiting}`.

Do not run `bd ready` as a second report.

## Run it by me

Optional gates on `intend` and `run` (`--plan` `--advise` `--ask`).
“Work out a plan then run it by me” is **plan + ask**. Architecture /
instrument also gets **advise** unless declined.

| Gate | Do | Do not |
|---|---|---|
| `--plan` | Intend the DAG. Skip if current already is it. | Re-plan unasked |
| `--advise` | `change` then `advise` | `act` |
| `--ask` | Pin current, present `map`, wait | `act`, `/run`. Next verb is `steer`. |

## Run campaign

`run.py` observes; the conductor follows one sibling skill per wave.
When every direct child of an epic is closed, the conductor closes
that epic (`bd epic close-eligible`) and re-observes before the next
stage or a halt. An epic with no children stays open.
Bare `/run` walks away (roll). `--wait` is desk mode. `--tidy` folds.
`/status` is the morning pile. `--until *` / `--interrupt` / `--only fold`
are one-release aliases.
A refused fold is not a stop — `--skip` that id and still **advise**
it. Same-family advise (ADR-005) **spawns** the other-family reader
(Opus vs a Codex/Grok author; Astra then Grok vs a Claude author). `--punt` only
when no other-family route exists — not a fake send-back, not a halt.

## Install

Claude: `claude --plugin-dir ./plugins/intention` or marketplace
`intention`. After a `main` commit or pull, `scripts/sync-harness-plugins.py`
refreshes the versioned marketplace cache so auto-update is not stuck on
the last version number. Enable the git hook once:
`python3 scripts/sync-harness-plugins.py --install-hooks`.

Grok: clone is enough (`.agents/skills/`). Or
`grok plugin marketplace add <this-repo>` and
`grok plugin install intention --trust`.

Codex: install the complete plugin so shared references, scripts, and agents
stay beside the skills:

```bash
codex plugin marketplace add /path/to/agent-plugin-bazaar
codex plugin add intention@agent-plugin-bazaar
```

Start a new Codex thread after install or update. Invoke by `$intend`,
`@intention:intend`, or skill match—never as a Claude slash command.

Hermes / Prime use the Agent Skills standard from a checkout whose
`.agents/skills/` entries point into this complete plugin tree. Do not
globally copy only `skills/`: Intention verbs also load the sibling
`references/`, `scripts/`, and `agents/` directories. Matrix:
[`references/harness.md`](references/harness.md).

New repo: run `setup` once (`/setup`, `$setup`). It installs nothing
into the repo it cannot explain: `bd init`, the `node` issue type,
`openspec/` skeleton, `.worktrees/`, `.spawns/`, `.omc/`, and `.omx/` in `.gitignore`,
group packets left tracked under `groups/` (live `inventory.json` stays local), and a
pointer in `AGENTS.md`/`CLAUDE.md`.
`--check` reports only.

Contracts: `docs/contracts/agent-surface.md`. Living specs:
`openspec/specs/`. Command index:
[`references/glossary.md`](references/glossary.md). Verb bodies:
`references/` (shared vocabulary; skills do not fork the surface).
Execution habits kept from the removed morphist dispatcher:
[`references/from-sprint-exec.md`](references/from-sprint-exec.md).

### Learning as the DAG advances

Say “activate this set” to grant continuing authority within the
intention's agreed scope, prepare contracts, and pause so you can read
them. Say “activate this set and run” or “run this whole intention” for
that same grant without the second pause: after `change`/`advise` the
session enters `/run`. The conductor records the grant on the root bead
(or existing chat DAG) and prepares nodes as dependencies land. Explicit
`--ask`, `--plan`, `--advise`, `--wait`, `--tidy`, and `--pause-before`
still win. `--go` / `--autonomous` skip the steer pause and are not
themselves a grant. Bare `/run` uses existing authority; it does not
invent a grant. `/run` waves when two+ disjoint writes are ready.

Before dispatch, `change` reconciles each node with upstream results and
current specs. “Still valid” is enough; routine refinements proceed, while
changed scope or architectural commitments return to you. Required reviews
cover the reconciled design. `activate all` still cannot skip this check.
Blocked descendants remain lightweight plans, and parallel waves prepare
every member. See [preparation](references/preparation.md).
