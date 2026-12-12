# verbs

What each dispatcher must produce. Folded from `deepen-verbs` on
2026-08-15 (S1–S4), later `add-intend-extract` and
`update-run-stages` on 2026-08-18, `update-run-ooda` and
`update-run-gates` on 2026-08-19, `add-steer-verb` on 2026-09-02,
`add-demo-verb` on 2026-09-15, `add-shape` on 2026-12-03.
Hosting is `packaging`. The agent surface is `docs/contracts/`.
This spec does not duplicate either.

## Purpose

`intend`, `steer`, `change`, `advise`, `act`, `demo`, `fold`, `brief`, `ready`,
`run`, and `consult` are complementary. They share
`plugins/intention/references/shared.md`. None redefines the packet.
`run` is the campaign; `steer` is human-gated guidance (not a campaign
wave); `demo` is the human trying the iteration; the others are stages
(or observe / disposable decide).

## ADDED Requirements

### Requirement: intend emits a DAG

`intend` SHALL observe living specs, in-flight changes, and learnings,
orient (load class × blast × lifecycle), and emit a DAG of nodes whose
landings are a verb-led change-id, `brief`, or `direct fix`. It SHALL NOT
implement, write SHALLs, or create `docs/sprints/`. Restore-only work
SHALL stop at `direct fix`.

#### Scenario: A goal becomes named landings

- GIVEN an intention that needs new behavior
- WHEN `intend` finishes
- THEN the ready-set names change-ids (or brief / direct fix), each with
  one acceptance surface, and no code has been written for architecture
  nodes that still need activation

### Requirement: intend default next is steer

After emitting the DAG, `intend` SHALL pin current, print a decision
briefing, and hand off to `steer` unless the human named `--go`,
“don't pause”, or `--autonomous`. `--ask` / “run it by me” SHALL
remain a pause with no `act`. “Activate this set” and “activate what we
just intended” SHALL record campaign authority on the root (bead or chat
DAG) and SHALL walk `change` then `advise` until contracts are ready,
then pause for map and briefing. “Run this whole intention” and a grant
followed by “and run” (including “activate this set and run”) SHALL
record that same authority and SHALL imply `--go` for that intention:
after contracts are ready the session SHALL enter `run` and SHALL NOT
pause for a second utterance. Explicit `--ask`, `--plan`, `--advise`,
`--wait`, `--tidy`, and `--pause-before` SHALL still win. `--go` and
`--autonomous` SHALL NOT themselves grant activation. `intend` SHALL NOT fold.

#### Scenario: Bare intend pauses at steer

- GIVEN `intend` finished a DAG with an architecture or human-gate node
- WHEN no `--go` / `--autonomous` was named
- THEN next is `steer` with a decision briefing
- AND no write `act` has started

#### Scenario: Activate this set then pause

- GIVEN the human said “activate this set” after intend
- WHEN change/advise for dependency-ready nodes in scope has finished
- THEN campaign authority is recorded
- AND the session pauses with map + briefing
- AND `run` has not started

#### Scenario: And run does not pause after contracts

- GIVEN the human said “activate this set and run” or “run this whole intention”
- WHEN change/advise for dependency-ready nodes in scope has finished
- THEN campaign authority is recorded
- AND the session enters `run` without waiting for another utterance
- AND an explicit `--wait` or `--ask` still stops on its own rule

### Requirement: change scaffolds OpenSpec-lite

`change` SHALL write `openspec/changes/<id>/{proposal,tasks}.md` and
delta specs. `proposal.md` SHALL start with `PENDING` or `ACTIVE BUILD`
and SHALL include a journey or `No new UI because <reason>`. It SHALL
skip scaffolding for restore-only work. It SHALL NOT fold.

#### Scenario: New behavior gets a PENDING change

- GIVEN a change-id from `intend`
- WHEN `change` runs and the human has not activated
- THEN `openspec/changes/<id>/proposal.md` exists with `> **PENDING**`
  and a journey section

### Requirement: act uses packets

`act` SHALL write a task packet and a signed result (solo on the bead
or in chat; groups under `groups/<id>/`). It SHALL NOT write `.omc/`.
Foreign harnesses SHALL receive that packet, never a slash command.
Edits SHALL commit-on-red on exact paths. Focused verify SHALL be the
only task gate.

#### Scenario: Codex is assigned a node

- GIVEN `act` routes a node to Codex
- WHEN it dispatches
- THEN Codex is given the packet (bead note, chat, or
  `groups/<id>/packet.json`), not `/act`

### Requirement: fold archives

`fold` SHALL apply deltas to `openspec/specs/`, move the change to
`openspec/changes/archive/YYYY-MM-DD-<id>/`, amend `ARCHITECTURE.md`
when shape changed, and append surprises to `docs/LEARNINGS.md`. It
SHALL refuse PENDING and PARKED. Before applying a `MODIFIED` or
`REMOVED` requirement, `fold` SHALL compare that requirement's text in
the working tree with its text in the base blob recorded on the block.
When they differ, `fold` SHALL apply nothing from that change and SHALL
leave the change directory in place. A missing base comment SHALL NOT
refuse during the release that introduces the check. The folder SHALL
diff an unstamped requirement by hand and record the base before applying
when the paste still matches.

#### Scenario: Active change after act

- GIVEN `openspec/changes/<id>/` is ACTIVE BUILD and owed tasks are done
- WHEN `fold` finishes
- THEN `openspec/changes/<id>/` is gone, the archive directory exists,
  and every SHALL from the deltas appears in `openspec/specs/`

#### Scenario: Stale paste is not applied

- GIVEN an ACTIVE BUILD change whose MODIFIED block records a base blob
- AND that living requirement's text has changed since the blob
- WHEN `fold` runs
- THEN it applies nothing from that change
- AND the change directory stays under `openspec/changes/`

### Requirement: Stale fold base is change, not fold

A `MODIFIED` or `REMOVED` requirement whose recorded base blob does not
match that requirement's text now SHALL NOT be fold-legal. On `roll`,
`ask`, and `--until fold`, `run` SHALL set `next` to `change` for that
id, with reason `stale-base`, and SHALL NOT set `next` to `fold`. The
same campaign SHALL re-paste the requirement from the living spec before
folding it. The re-paste SHALL keep clauses that exist now and that this
change did not mean to remove. `--skip` SHALL NOT turn that id into
advise. A missing base comment SHALL leave the change fold-legal for
this release. An architecture or instrument contract whose re-paste
changes the contract SHALL owe `Fresh advise after preparation`. A clean
fold-legal change SHALL still fold ahead of a stale one.

#### Scenario: Stale paste returns to change

- GIVEN roll, and an ACTIVE BUILD change whose owed boxes are checked
- AND its MODIFIED requirement's base blob differs from the living text
- WHEN `run` observes
- THEN `next` is `change` and the reason is `stale-base`
- AND `stop` is not set

#### Scenario: A clean fold still goes first

- GIVEN roll, one stale fold-legal change, and one clean fold-legal change
- WHEN `run` observes
- THEN `next` is `fold` and the focus is the clean change

### Requirement: advise is the read between change and act

`advise` SHALL load an in-flight change, assign a review-pair from
`ladder.json` (`architecture-review` reader, optional Fable consult),
and write `openspec/changes/<id>/reviews/<date>-advise.md` plus a
signed result with `permission: read`. It SHALL NOT edit product
paths, fold, or implement leftover notes. Verdict SHALL be `accept`
or `send-back`. Notes belong in the review body, not in the
verdict. A historical `accept-with-nits` banner SHALL still count
as `accept`. `send-back` SHALL add owed boxes
on the change and SHALL NOT flip the banner. The change author SHALL
NOT be the sole accepting reader.

#### Scenario: Architecture change after scaffold

- GIVEN `openspec/changes/add-buzz-local-client/` is ACTIVE BUILD
- WHEN `advise` runs
- THEN a review file exists under `reviews/`
- AND no file under `lib/` or `native/` was edited

#### Scenario: Send-back blocks act

- GIVEN the last advise verdict is `send-back`
- WHEN `conductor.py ready` lists implement nodes of that change
- THEN they are not `dispatchable`

### Requirement: steer elicits human direction before change

`steer` SHALL load the current intend DAG (or a named epic / bead /
change-id) and elicit architecture and direction through
multiple-choice menus. Every menu SHALL include a recommended
option first and skip. It SHALL NOT add a separate decide-for-me
choice; picking recommended is that choice. It SHALL record decisions on the
node's bead (`design` / notes). If `openspec/changes/<id>/` exists
and is not archived, it SHALL also write `steer.md` there. It SHALL
NOT write SHALLs, implement, fold, or `act`. It SHALL NOT invent
`/ask` or a fourth store. It SHALL NOT be a default `/run` wave.

Elicitation depth SHALL follow the highest node's density, or
`--lean` / `--explicit`. `standard` SHALL menu only HIGH / CRITICAL
forks. Skip SHALL leave a fork open and SHALL NOT block siblings.

#### Scenario: Architecture node after intend

- GIVEN `map --current` is `mjolnir-mesh-st1` and
  `identikey-core-trr.1` needs direction
- WHEN `steer` runs
- THEN the human is offered menus with a recommended option and skip
- AND decided forks are appended on the bead
- AND no living-spec SHALL was written

#### Scenario: Steer invents no tracker

- GIVEN a proposal stores steer state in a new file besides beads
  and `openspec/changes/<id>/steer.md`
- WHEN it is reviewed
- THEN it is rejected against this requirement

### Requirement: Shared references, not four surfaces

The skills `intend`, `steer`, `change`, `advise`, `act`, `fold`,
`brief`, `debrief`, `map`, `ready`, `run`, `consult`,
and `demo` SHALL load
`plugins/intention/references/shared.md` and SHALL NOT restate
packet fields or topology wirings. Adding a tenth law to a skill
body instead of `docs/contracts/` is a defect.

#### Scenario: Packet field lookup

- GIVEN an agent running `act` needs the `capability` rule
- WHEN they follow the skill
- THEN they are sent to `docs/contracts/agent-surface.md`, not a
  second field table inside `act/SKILL.md`

### Requirement: run conducts a campaign

`run` SHALL walk the ready-set under a stop policy (`--until`,
`--autonomous`, `--pause-before`, `--max-inflight`) and SHALL invoke
stage verbs by reading `plugins/intention/skills/<stage>/SKILL.md` at
the wave it enters that stage. It SHALL accept an optional scope.
It SHALL set `next` from this decision table (not a preference
order). A **verb-led change-id** is a kebab matching
`^(add|update|remove|refactor)-[a-z0-9]+(?:-[a-z0-9]+)*$`. Any
other scope SHALL be a **goal**.

- `intend` when the scope is a goal, or when a surprise needs a
  new Observe
- `change` when the scope is a verb-led change-id that has no
  `openspec/changes/<id>/` directory
- `advise` when that change is ACTIVE BUILD architecture/instrument
  with no accepting review
- `act` when the change is dispatchable write work
- `fold` when `--until fold` (or equivalent) is set and fold is
  legal: banner `ACTIVE BUILD`, no open owed checkbox, not
  `PARKED`

`ready` SHALL remain the card's observe, not a `next` stage.
`brief` SHALL remain disposable and SHALL NOT be a campaign stage.

It SHALL NOT inline those skill bodies into `run/SKILL.md`. It SHALL
NOT implement a node except by dispatching `act`. It SHALL NOT fold
except when `--until fold` (or equivalent) is set and fold is legal.
It SHALL NOT flip a PENDING banner. Foreign harnesses SHALL receive
a task packet and SHALL NOT receive `/run`. `workers_launched` SHALL
stay 0. The conductor SHALL persist `act` on current HEAD and SHALL
follow `next: fold` when fold is legal. It SHALL NOT halt `act` or
`fold` because the branch is not `main`. Current HEAD SHALL be the
default, not an absolute restriction. The conductor MAY switch or create a
branch when the user requests it, the task explicitly targets one, or the
workflow requires a known branch transition. Before transitioning it SHALL
resolve the exact target and protect dirty worktree changes. Before persisting,
it SHALL determine whether the current branch backs an open pull request. If it
does and the task is not explicitly follow-up work for that pull request, the
conductor SHALL NOT append commits to that branch; it SHALL move the work to an
appropriate task branch after protecting the worktree. It SHALL NOT invent a
branch solely to implement an `act` when the current branch is otherwise an
appropriate target. A failed `take` or empty wave SHALL NOT be a campaign stop.

#### Scenario: Fold is not skipped for a feature branch

- GIVEN `--until roll`, fold-legal `add-x`, and HEAD is
  `feat/mcp-storefront`
- WHEN `run` observes `next: fold`
- THEN the conductor folds on that HEAD
- AND does not invent a checkout or a halt

#### Scenario: Explicit branch transition is allowed

- GIVEN the task targets a named branch or its workflow requires a known branch transition
- AND dirty worktree changes are protected
- WHEN the conductor executes the task
- THEN it may create or switch to the resolved branch
- AND it does not invent an unrelated implementation branch

#### Scenario: Unrelated task does not extend an existing pull request

- GIVEN the current branch backs an open pull request
- AND the current task is not explicitly follow-up work for that pull request
- WHEN the conductor prepares to persist the task
- THEN it protects dirty work and moves the task to an appropriate branch
- AND it does not append commits to the pull request branch

`stop: no-ready` SHALL mean the observe script is missing. A missing
`openspec/` tree with a named verb-led change-id SHALL be
`next: change`, not `no-ready`. A missing `openspec/` tree with a
goal that is not a change-id SHALL be `next: intend`, not
`no-ready`.

`--until advise` SHALL dispatch `next: advise` when a read is owed
and SHALL NOT dispatch `act`. `--until activation` SHALL stop on
PENDING. `--until empty` SHALL walk change → advise → act until
nothing is dispatchable.

`--autonomous` SHALL suppress the post-intend steer pause and mid-run
steer halt, route judgment through consult-before-ask, defer by-eye
gates to an EYES list, and SHALL NOT flip a human-verify box or
perform deploy / force-push / secret-exposing work. It SHALL NOT flip
PENDING without a recorded grant. A veto or true blocker SHALL park
that subject and SHALL NOT stop unrelated dispatchable nodes unless
`--until ask`. Review afterwards is `map` / `demo` / `status`.

#### Scenario: Named landing has no change directory

- GIVEN `/run add-sheaf-type` and no `openspec/changes/add-sheaf-type/`
- WHEN `run.py` observes
- THEN the card has `next: change` and `focus: add-sheaf-type`
- AND `stop` is not `no-ready`

#### Scenario: Goal is not a change-id

- GIVEN `/run we need extract-from on intend` and that string is
  not a verb-led change-id
- WHEN `run.py` observes
- THEN the card has `next: intend`
- AND `workers_launched` is 0

#### Scenario: Until fold when fold is legal

- GIVEN `--until fold` and an ACTIVE BUILD change whose owed boxes
  are checked
- WHEN `run.py` observes
- THEN the card has `next: fold`
- AND no worker is launched

#### Scenario: Architecture owes a read before a write

- GIVEN `add-x` is ACTIVE BUILD, in `needs_advise`, and also has
  open owed boxes
- WHEN `run` observes with `--until empty`
- THEN `next` is `advise`, not `act`

#### Scenario: Until advise runs the read and not the write

- GIVEN dispatchable write nodes and `--until advise`
- WHEN a read is owed
- THEN `next` is `advise` and no PENDING banner is flipped
- AND `act` is not dispatched

#### Scenario: Until advise with no read owed

- GIVEN ready write nodes, no `needs_advise`, and `--until advise`
- WHEN `run` observes
- THEN it stops and does not set `next: act`

#### Scenario: Autonomous does not forge eyes

- GIVEN `--autonomous` and a node whose acceptance is by-eye
- WHEN that node is reached
- THEN the box stays unchecked, the item is listed under EYES, and
  the run continues elsewhere if anything else is dispatchable

#### Scenario: Foreign worker never sees /run

- GIVEN `run` assigns a node to Codex
- WHEN it dispatches
- THEN Codex is given a packet, not `/run` or `/act`

### Requirement: Execution frontier preparation

Before dispatch, the conductor SHALL reconcile each candidate with its
upstream results and usable artifacts, current code and living specs, and
relevant learnings. Activation SHALL NOT establish preparedness. Blocked
descendants SHALL remain provisional goals, dependencies, assumptions, and
intended acceptance rather than require fully designed contracts up front.

Change/architecture/instrument nodes SHALL use `change`; brief nodes SHALL
use `brief`; direct fixes SHALL use a lightweight check. A preparation note
in the existing bead or proposal SHALL identify input references, outcome,
and authority. Unchanged inputs and contracts MAY reuse preparation after
checking them, including on resume; unrelated commits SHALL NOT invalidate
it. Still-valid contracts SHALL NOT require manufactured delta edits.

Routine refinements within authority SHALL continue. Changed scope or
architectural commitments SHALL return through intend/steer for a human
decision; stale nodes SHALL NOT dispatch. Revised architecture/instrument
contracts SHALL add the owed task `Fresh advise after preparation`.
An unchecked marker SHALL make `needs_advise` true despite historical
acceptance; only a fresh accepting reader SHALL close that marker, recording
the reviewed contract reference. Send-back SHALL leave it open.

The conductor SHALL re-observe after contract, dependency, activation, or
review changes. Every parallel candidate SHALL be prepared before packets
are refreshed and disjointness computed; dispatch SHALL be restricted to
prepared, authorized, in-scope candidates. The run card SHALL expose
`prepare_before_act` candidates for act decisions and an empty list for
non-act decisions. This metadata SHALL NOT claim semantic preparation or
grant authority; direct act and older cards SHALL obey the same policy.

#### Scenario: Activated downstream design is stale

- GIVEN an activated node whose upstream result changes its assumptions
- WHEN it becomes dispatchable
- THEN change reconciles the contract before act and revised architecture
  requires fresh advise even when an old accept exists

#### Scenario: No design change needed

- GIVEN prepared inputs and contract remain unchanged
- WHEN the conductor checks again
- THEN it may dispatch without rewriting deltas or repeating a change loop

#### Scenario: Parallel preparation

- GIVEN two disjoint ready candidates and an unrelated global wave candidate
- WHEN run selects a wave
- THEN every selected member has current preparation and refreshed packets
  and the unrelated candidate is excluded

### Requirement: Bounded campaign activation

A human instruction to run a whole named intention SHALL grant continuing
activation/write authority within its agreed goals, non-goals, and
architectural commitments. The conductor SHALL record the instruction and
bounds on the existing root bead or chat DAG. Bare run SHALL NOT invent
this grant. Only change SHALL apply it after preparation to dependency-ready
PENDING nodes, including existing proposals; blocked descendants SHALL NOT
be pre-activated by the conductor. Explicit activation SHALL remain valid
within its approved scope but SHALL NOT waive preparation.

Run SHALL consider eligible PENDING nodes covered by that recorded grant
before treating activation as terminal, follow change, then re-observe.
Explicit plan/ask/advise/wait/tidy/pause boundaries and skip/punt policy
SHALL take precedence. PARKED, sensitive permission, unresolved ambiguity,
explicit human gates, and ASK/EYES SHALL NOT be bypassed. Missing authority
SHALL leave PENDING. Changed commitments SHALL require a human decision.

#### Scenario: Existing draft within campaign bounds

- GIVEN a recorded whole-intention grant and a dependency-ready PENDING draft
- WHEN change confirms or refines its contract within the grant
- THEN change may activate it and run re-observes before execution

#### Scenario: No grant or explicit stopping boundary

- GIVEN bare run without campaign authority, or run with an explicit wait gate
- WHEN a PENDING node is encountered
- THEN existing activation and stopping rules apply without automatic activation

#### Scenario: Discovery changes commitments

- GIVEN a whole-intention grant
- WHEN preparation discovers a scope or architectural commitment change
- THEN the affected branch returns to the human and unrelated eligible work
  can continue under existing campaign policy

### Requirement: intend emits density

`intend` SHALL set `density` on each node (lean / standard / explicit)
from `docs/contracts/dispatch.md`. Blast may raise density, never lower
it. A weaker assignee MAY consult a stronger model for `explain` or
`replan`; it SHALL NOT hand off the write.

#### Scenario: Flash node is explicit

- GIVEN `intend` assigns a mechanical node to a cheap / explicit-tier
  worker
- WHEN the DAG is written
- THEN that node names `density: explicit` and one focused acceptance

### Requirement: act reads the distilled face

`act` SHALL treat `distilled` (or the output of
`plugins/intention/scripts/distill-result.py`) as the conductor's
default read. The full report remains at `raw_ref`. The conductor of
an isolation boundary SHALL persist; workers inside that boundary SHALL
NOT be told "do not commit" in the packet.

#### Scenario: Conductor does not open the transcript

- GIVEN a worker returned a signed result with `raw_ref`
- WHEN the conductor classifies the node
- THEN it reads `distilled` and only opens `raw_ref` when investigating

### Requirement: act dispatches a disjoint ready-set

`act` SHALL admit a write node only when
`plugins/intention/scripts/conductor.py ready` lists it as
`dispatchable`. A node is dispatchable when its inbound deps are
closed and its `constraints.paths` do not overlap an in-flight
write-set. Overlap SHALL defer that node; it SHALL NOT stop the tree.

#### Scenario: Overlapping in-flight is deferred

- GIVEN node A `in_progress` on `plugins/intention/scripts/conductor.py`
  and node B ready on that same path
- WHEN `conductor.py ready` runs
- THEN A is not dispatchable and B is `deferred`, and an unrelated
  ready node on another path remains dispatchable

### Requirement: conductor persists in the isolation boundary

When `act` isolates a node in a worktree, the conductor SHALL persist
with `conductor.py persist` on exact paths. Worker packets SHALL NOT
contain a commit exemption (`do not commit`, `don't commit`, or
`do_not` containing `commit` / `git`). `do_not: ["push"]` remains
allowed.

#### Scenario: lint rejects a commit exemption

- GIVEN a packet whose `do_not` includes `commit`
- WHEN `conductor.py lint-packet` runs
- THEN it exits non-zero

#### Scenario: persist commits only declared paths

- GIVEN a worktree from `conductor.py isolate` with two dirty files
- WHEN persist is given one path
- THEN the commit contains only that path

### Requirement: act stages a unique prompt file

`act` SHALL launch a worker only after
`plugins/intention/scripts/spawn.py stage` has written a unique
prompt file. The prompt file SHALL be non-empty. A missing or empty
prompt SHALL fail before any worker starts. Two stages SHALL not share
a path.

#### Scenario: Empty prompt never launches

- GIVEN `spawn.py` is asked to run a spec whose `prompt_file` is
  missing or zero bytes
- WHEN `run` starts
- THEN it exits non-zero and no adapter process is started

### Requirement: stall is infra-red

If a spawned adapter exceeds `timeout_sec`, `spawn.py` SHALL kill it
and emit a distilled face with `disposition: infra-red` and a stall
blocker. It SHALL NOT blame the node's code.

#### Scenario: Sleep past timeout

- GIVEN an exec adapter that sleeps longer than `timeout_sec`
- WHEN `spawn.py run` finishes
- THEN the face disposition is `infra-red`

### Requirement: packet-only gets no slash command

A `surface: packet-only` (or cloud `interface`) prompt SHALL contain
the inlined packet and SHALL NOT contain `/act`, `/intend`,
`/meta-execute`, or `/run`.

#### Scenario: Codex-shaped stage

- GIVEN a packet with `surface: packet-only`
- WHEN `spawn.py stage` writes the prompt
- THEN the prompt has no `/act` and names the packet path

### Requirement: intend and act resolve the ladder file

`intend`, `act`, `advise`, `consult`, `fold`, and `run` SHALL assign agents
from `plugins/intention/references/ladder.json` via the shared ladder resolver.
They SHALL NOT invent a second assignment or model-version table. An explicit
human pick SHALL always win, including when recent health is degraded, but the
system SHALL report that warning.

The ladder SHALL use stable version-free route ids and one family registry that
maps each family to the concrete model id sent to its adapter. Family mappings
SHALL record when they were verified. A route that selects an older concrete
model SHALL provide a `pin_reason`. Historical route ids MAY remain migration
aliases for one release.

The default order SHALL be Sonnet then Terra for known/mechanical work; Sol
then Opus for implementation/thinking; Opus then Fable 5.2 for design; Astra,
then Opus, then Fable 5.2 for planning; Opus then optional Grok for fold; and
Astra, then Grok, then Fable 5.2, then Opus for architecture review. Fable
5.2 SHALL resolve to `claude-fable-5-2`. Fable 5.1 SHALL NOT be configured
and SHALL NOT alias to Opus. Sol and Terra SHALL NOT be architecture-review
routes. Grok routes SHALL resolve to Grok 4.7.

Opus SHALL be the assignee for an ordinary initial architecture draft. Fable
5.2 SHALL draft that architecture, and SHALL take plan consult, only when the
blast is high or a human names Fable. The session driver, often Grok, MAY edit
that draft. The author family passed to review SHALL be that driver. Ordinary
gating review SHALL select Astra and SHALL NOT rotate after an accept. A high
blast (schema, deletion, protocol, or durability) SHALL select Fable 5.2 when
that route is eligible. A send-back SHALL return to that review's reader when
the route is still eligible.

#### Scenario: Known coding task

- GIVEN shape `known`
- WHEN `ladder.py assign --shape known` runs
- THEN the assignee is the latest configured Sonnet (`skill-host`, density `explicit`)
- AND Terra is the next route

#### Scenario: Planning order

- GIVEN shape `plan`
- WHEN assignment runs
- THEN Astra is first, Opus is second, and Fable 5.2 is third
- AND an ordinary plan assignment does not select Fable
- AND no Fable 5.1 or Sol planning route exists

#### Scenario: High blast review is Fable

- GIVEN blast `schema` and a non-Anthropic author
- WHEN `vary-reader` runs
- THEN the reader is Fable 5.2
- AND the reason is `high-blast`

#### Scenario: High blast skips an Anthropic author

- GIVEN blast `deletion` and an Anthropic author
- WHEN `vary-reader` runs
- THEN Fable is not the reader
- AND the reason is `high-blast-author-skipped`

#### Scenario: Architecture review order

- GIVEN shape `architecture-review`
- WHEN assignment runs for a Grok author
- THEN Astra is first, Grok 4.7 is second, Fable 5.2 is third, and Opus is fourth
- AND no Fable 5.1, Sol, Terra, or pinned Opus 4.8 review route exists

#### Scenario: Ordinary review stays with Astra

- GIVEN the latest accepting architecture reader is Astra and the author is Grok
- WHEN `vary-reader` runs with no high blast
- THEN the reader is Astra again

#### Scenario: Design draft is Opus

- GIVEN shape `design` and no high blast
- WHEN assignment runs
- THEN Opus is first and Fable 5.2 is the fallback

#### Scenario: High blast draft is Fable

- GIVEN shape `design` and blast `schema`
- WHEN `vary-reader` runs for a non-Anthropic author
- THEN the drafter is Fable 5.2
- AND the concrete model is `claude-fable-5-2`

#### Scenario: Cross-family review by default

- GIVEN the first architecture-review route shares the author's vendor family
- WHEN automatic assignment runs
- THEN it skips that route and selects the first executable different-family reader
- AND a human may explicitly override the skip

### Requirement: model routes separate configuration, executability, and health

The shared resolver SHALL distinguish configured routes, executable routes for
the requested permission, and recent adapter/model/credential health.
Configured SHALL be pure ladder truth. Executable SHALL be recomputed from the
available adapter, CLI, credentials, and permission; an OpenAI API key without
a write-capable harness SHALL NOT make a write route executable.

Health SHALL be `verified`, `unknown`, or `degraded`. Verified and unknown
routes SHALL remain eligible in configured priority order. Automatic selection
SHALL skip degraded routes without reordering the remaining priorities and
SHALL take at most two fallback hops. Explicit human selection SHALL not be
blocked by health.

Only infrastructure evidence SHALL affect health. A successful execution SHALL
remain verified for 60 minutes then become unknown. Quota failure SHALL remain
degraded until an explicit reset or 30 minutes. Authentication failure SHALL
remain degraded until credential identity changes or 24 hours. Model-not-found
SHALL remain degraded until the family mapping changes. Two stalls within 15
minutes SHALL degrade the route for 15 minutes. Task-red and baseline-red SHALL
NOT degrade model health.

#### Scenario: API key is read-only executability

- GIVEN Codex CLI is absent and only an OpenAI API key is present
- WHEN a read-only Astra consult is resolved
- THEN the route may be executable
- WHEN a Sol implementation write is resolved
- THEN that route is not executable

#### Scenario: Unknown health remains usable

- GIVEN the highest-priority executable route has no recent evidence
- WHEN automatic assignment runs
- THEN it remains eligible as `unknown`

#### Scenario: Quota fallback preserves priority

- GIVEN the first route has a recent quota failure and the next two routes are executable
- WHEN automatic assignment runs
- THEN it skips the degraded first route and selects the second route
- AND it does not reorder the remaining routes

#### Scenario: Human pick overrides degraded health

- GIVEN a human explicitly selects a degraded route
- WHEN assignment runs
- THEN it returns that route with a health warning
- AND it does not silently substitute another model

### Requirement: take is the node mutex

`act` SHALL call `conductor.py take` with the explicit current campaign id
before staging a write worker. `take` marks the node `in_progress`, records the
holder, and writes a held act lease containing the node, campaign id, and
`constraints.paths`. A second take of the same node SHALL fail. `release`
releases that lease and frees its campaign slot. Bead status alone SHALL NOT be
treated as a held act lease. Overlapping write-sets across all held leases SHALL
stay `deferred`, including leases belonging to other campaigns.

#### Scenario: Second take is rejected

- GIVEN node C is dispatchable
- WHEN `take --node C` succeeds and is run again
- THEN the second take exits non-zero and C stays `in_progress`

#### Scenario: Cross-campaign overlap remains deferred

- GIVEN campaign A holds a lease whose paths overlap candidate C in campaign B
- WHEN campaign B asks whether C is dispatchable
- THEN C is deferred even though campaign A's lease consumes none of campaign B's slots

### Requirement: max_inflight caps campaign act leases

`run` SHALL pass the pinned intention/root id as an explicit campaign id to
`conductor.py ready`, `wave`, and `take`. Those operations SHALL apply
`max_inflight` from `ladder.json`, then `ACT_MAX_INFLIGHT`, then
`--max-inflight` against held act leases carrying that campaign id. Global bead
`in_progress` status and leases belonging to other campaigns SHALL NOT consume
the current campaign's slots. When no campaign slot remains, otherwise-ready
nodes SHALL be `capped`, not `dispatchable`.

#### Scenario: Unrelated project tracking does not exhaust a campaign

- GIVEN nineteen unrelated beads are `in_progress`
- AND the current campaign has no held act leases
- AND `max_inflight` is 2
- WHEN `ready` runs for the current campaign
- THEN it reports two free campaign slots

#### Scenario: Same-campaign leases consume the cap

- GIVEN two held act leases carry the current campaign id
- AND `max_inflight` is 2
- WHEN `ready` runs for that campaign
- THEN otherwise-ready nodes are capped

#### Scenario: Status without a lease consumes no slot

- GIVEN a current-campaign bead is `in_progress` without a held act lease
- WHEN `ready` runs for that campaign
- THEN that bead status does not reduce the campaign's free-slot count

#### Scenario: Release restores capacity

- GIVEN a campaign has reached its act-lease cap
- WHEN one of its held leases is released
- THEN the next `ready`, `wave`, and `take` observe the restored slot

### Requirement: claude adapter is live print mode

`spawn.py run --adapter claude` SHALL invoke `claude -p` with the concrete
model id resolved from the packet's model family and with the route's explicit
effort. The prompt SHALL be written to stdin, not argv. Packet-only runs SHALL
pass `--disable-slash-commands`. Tests MAY stub the binary.

#### Scenario: Stub records resolved model

- GIVEN a fake `claude` on PATH and a route whose family is `sonnet`
- WHEN `run --adapter claude` executes
- THEN the fake argv includes `-p` and the family registry's concrete Sonnet id
- AND the prompt body is on stdin, not argv

### Requirement: codex adapter is live exec stdin

`spawn.py run --adapter codex` SHALL invoke `codex exec -` with
the prompt on stdin, not argv. Shared effort SHALL map to
`-c model_reasoning_effort`. Tests MAY stub the binary.

#### Scenario: Stub records stdin prompt

- GIVEN a fake `codex` on PATH
- WHEN `run --adapter codex` executes
- THEN the fake argv ends with `-`
- AND the prompt body is on stdin, not argv

### Requirement: consult is a second opinion, not advise

`spawn.py consult` SHALL ask spawnable ladder readers (default
shape `architecture-review`) with the brief on stdin / `--goal`.
It SHALL NOT write `openspec/changes/*/reviews/`, flip a banner, or
unblock `act`. `--panel` SHALL fan out every spawnable reader.
`--id` is a human pick. Unspawnable harnesses (no CLI adapter)
SHALL be skipped. Verdicts SHALL be `agree` / `caution` / `dissent`.

#### Scenario: Stub consult is not advise

- GIVEN a fake `claude` on PATH and `--id fable-arch-review`
- WHEN `consult --goal "…" ` executes
- THEN the prompt asks for `CONSULT:` not `ADVISE:`
- AND stdout is opinions JSON, not a change review file

### Requirement: intend extract-from named items

When `intend` is given `--extract-from` with one or more items, it
SHALL observe those items before orient and split. Usual items SHALL
be bead ids and epic ids. Observe SHALL report records of action
(descriptions, acceptance, comments, close reasons, signed results,
blocking edges that resolve) and insight into the intent those
records imply. It SHALL NOT dump full transcripts into the DAG. It
SHALL NOT implement. A missing or unreadable item SHALL be named as
unresolved and SHALL NOT be invented. Absence of the flag SHALL keep
today’s observe (living specs, in-flight changes, learnings).

An item MAY be a shape path (a document written by `shape`, by default
under `docs/shapes/`). For a shape, observe SHALL report its Decided
statements as constraints, its Direction rows as candidate nodes, and
its Open rows as questions. The DAG SHALL NOT contradict a Decided
statement. An Open row SHALL NOT become a build node; it MAY become a
steer question or a spike. The intention SHALL cite the shape path.
`intend` SHALL NOT edit the shape, and extraction SHALL NOT consume it.

#### Scenario: Extract from an epic

- GIVEN epic `bazaar-db8` has children, comments, and a close on
  `bazaar-db8.1`
- WHEN `intend --extract-from bazaar-db8` runs
- THEN the output includes action records from that epic and insight
  into intent
- AND then Orient and a DAG
- AND no product paths were edited for architecture nodes that still
  need activation

#### Scenario: No flag stays blank-page

- GIVEN no `--extract-from`
- WHEN `intend` runs
- THEN observe is living specs, in-flight changes, and learnings
- AND the run is not rejected for lacking extract-from

#### Scenario: Missing item is named

- GIVEN `--extract-from` names an id that does not resolve
- WHEN `intend` observes
- THEN that id is reported unresolved
- AND no invented trail is presented as fact

#### Scenario: Extract from a shape

- GIVEN `docs/shapes/sign-in.md` marks one journey Decided as not
  offered, two journeys Direction, and two Open
- WHEN `intend --extract-from docs/shapes/sign-in.md` runs for one of
  the Direction journeys
- THEN observe lists the Decided statements as constraints
- AND the DAG has nodes for that Direction journey and cites the shape
- AND no node builds the journey that is not offered
- AND the Open rows appear as questions or spikes, not build nodes
- AND the shape file is unchanged

### Requirement: run gate defaults

`--until roll` SHALL be the default walk: fold-legal inflight →
send-back amend → advise → act → bead landing/`change` → leftover
task/`intend`. It SHALL park ASK / EYES / PENDING on the card `ask`
list and SHALL continue unrelated dispatchable work. It SHALL NOT
stop on elicitation. It SHALL NOT flip PENDING or by-eye boxes.

`--until empty` SHALL be the cautious walk: `change` → `advise` →
`act`. It SHALL stop at PENDING, ASK, and fold. It SHALL NOT emit
`next: fold`. It SHALL NOT emit `next: intend` unless the scope
fails the verb-led change-id detector named by `update-run-ooda`
(`^(add|update|remove|refactor)-[a-z0-9]+(?:-[a-z0-9]+)*$`).

`--until fold` SHALL use that same change's legal-fold predicate
(ACTIVE BUILD, no open owed checkbox, not PARKED). It SHALL NOT
define a second fold rule. Unscoped `--until fold` SHALL scan
inflight for that predicate. `--until advise`, `--until activation`,
and `--until ask` SHALL keep their existing stop meanings.

`--autonomous` SHALL suppress the post-intend steer pause and SHALL
NOT halt the campaign to wait for steer. It SHALL NOT change the
observe walk (default remains `--until roll`). It SHALL NOT flip
PENDING or by-eye boxes without a recorded grant. Combined with an
explicit `--until` it SHALL use that walk. It SHALL NOT deploy.
Review afterwards is `map` / `demo` / `status`.

#### Scenario: Empty does not fold

- GIVEN `--until empty` and an ACTIVE BUILD change whose owed boxes
  are checked
- WHEN `run.py` observes
- THEN `next` is not `fold`
- AND the card stops empty if nothing else is dispatchable

#### Scenario: Empty does not intend a change-id

- GIVEN `--until empty` and scope `add-x` which is a verb-led
  change-id
- WHEN `run.py` observes
- THEN `next` is not `intend`

#### Scenario: Until fold cites ooda's legal-fold predicate

- GIVEN `--until fold` and a change that is ACTIVE BUILD, has no
  open owed checkbox, and is not PARKED
- WHEN `run.py` observes
- THEN fold is legal under the predicate `update-run-ooda` named
- AND this requirement does not invent a second predicate

#### Scenario: Autonomous does not flip PENDING

- GIVEN `--autonomous` and a PENDING change
- WHEN `run` would next owe activation
- THEN the banner stays PENDING
- AND `next` is not `act`

#### Scenario: Bare run uses the roll table

- GIVEN no `--until` and `openspec/changes/add-x/` is fold-legal
- WHEN `run.py` observes unscoped
- THEN `next` is `fold` and `focus` is `add-x`

### Requirement: debrief expands a finished or failed unit

`debrief` SHALL take a just-finished or failed unit (bead id,
change-id, or signed result) and emit an expansion: what happened,
context the brief did not have, takeaways, and what the next
`intend` should extract. It SHALL stop so a human can process. It
SHALL NOT implement, fold, or treat the debrief page as durable
truth. Hard-won facts SHALL go to `docs/LEARNINGS.md` as one dated
line each. It SHALL NOT be a default `/run` wave.

#### Scenario: Finished unit

- GIVEN a closed bead or a signed result with `disposition: pass`
- WHEN `debrief` runs on that id
- THEN the output names what landed, takeaways, and what intend
  should extract
- AND no product paths were edited

#### Scenario: Failed unit

- GIVEN a signed result with `disposition` other than `pass`, or a
  parked / task-red node
- WHEN `debrief` runs on that id
- THEN the output names what was tried, what broke, takeaways, and
  what intend should extract
- AND the banner of any in-flight change is unchanged

#### Scenario: Debrief is not a spec

- GIVEN a debrief page from last week
- WHEN an agent cites it as current behavior
- THEN that citation is wrong; living spec, ADR, or LEARNINGS.md is
  the residue
### Requirement: map reprints the intend DAG with live residue

`map` SHALL print the intend-dag shape (intention, orient if known,
per-node goal/landing/deps, ready-set, needs activation, **decision
briefing**, next) plus live **Status**, **Wave**, and **Outcome**
for each node. Status SHALL come from the tracker. Wave SHALL name
the last known stage (change banner, advise verdict, act
disposition, fold/archive). Outcome SHALL be the signed result
`distilled.summary` or the bead close reason. Decision briefing
SHALL name upcoming activation / send-back / change forks, why they
matter, downstream ids, and open steer residue, enough to prime a
context switch. It SHALL NOT implement, unpark, or invent a second
store. It SHALL NOT be a default `/run` wave.

No scope SHALL list open epics and their children. A named epic,
bead, or change-id SHALL focus that graph.

#### Scenario: Map an epic

- GIVEN epic `bazaar-6os` has a closed child `add-debrief-verb`
- WHEN `map bazaar-6os` runs
- THEN the page has a DAG node for that child
- AND Status is closed
- AND Outcome is the close reason or distilled summary

#### Scenario: Map invents no tracker

- GIVEN a proposal stores map state in a new file besides beads
  and openspec
- WHEN it is reviewed
- THEN it is rejected against this requirement

#### Scenario: Map briefs upcoming decisions

- GIVEN a pinned DAG with PENDING `add-pend-it`
- WHEN `map` runs
- THEN the page has a Decision briefing naming that node
- AND Next still offers `steer` first
### Requirement: run roll walks while unblocked

`--until roll` SHALL observe openspec banners and unblocked beads
and SHALL set `next` from this table, first match wins:

1. fold-legal inflight change (no scope required) → `fold`
2. last advise is `send-back` on an ACTIVE BUILD change → `change`
3. `needs_advise` → `advise`
4. READY write → `act`
5. unblocked bead whose title names a verb-led change-id and that
   directory does not exist → `change`
6. unblocked task or feature bead with no verb-led landing, that
   is not an epic and is not a graph node (`issue_type` `node`, or
   a legacy title starting with `nod-`) → `intend` (focus is that
   bead id)
7. else stop empty

It SHALL NOT intend epics. It SHALL NOT flip PENDING. Epics and
graph-node beads SHALL NOT auto-intend. `workers_launched` SHALL
stay 0. New graph nodes SHALL use beads type `node` and a readable
title, not a `nod-` prefix.

Unscoped `--until fold` SHALL scan inflight for fold-legal and
SHALL set `next: fold` on the first hit.

#### Scenario: Unscoped fold finds a legal change

- GIVEN `--until fold` or `--until roll`, no scope, and
  `openspec/changes/add-x/` is fold-legal
- WHEN `run.py` observes
- THEN `next` is `fold` and `focus` is `add-x`

#### Scenario: Send-back is amend not act

- GIVEN `--until roll` and `add-x` is ACTIVE BUILD whose last
  advise is `send-back`, and `add-x` is also READY
- WHEN `run.py` observes
- THEN `next` is `change` and `focus` is `add-x`

#### Scenario: Bead landing with no change dir

- GIVEN `--until roll`, no READY writes, and an unblocked bead
  titled `add-tatastu-host: …` with no `openspec/changes/add-tatastu-host/`
- WHEN `run.py` observes
- THEN `next` is `change` and `focus` is `add-tatastu-host`

#### Scenario: Epic does not auto-intend

- GIVEN `--until roll` and the only unblocked bead is an epic
- WHEN `run.py` observes
- THEN `next` is not `intend`

#### Scenario: Graph node type does not auto-intend

- GIVEN `--until roll` and the only unblocked bead has
  `issue_type` `node` and title `fileset organizer`
- WHEN `run.py` observes
- THEN `next` is not `intend`

#### Scenario: Legacy nod- title still does not auto-intend

- GIVEN `--until roll` and the only unblocked bead is a task
  titled `nod-empty-paths: …`
- WHEN `run.py` observes
- THEN `next` is not `intend`

### Requirement: run closes a finished epic

On `--until roll` or `--until ask`, an open epic whose every direct
child bead has status `closed` SHALL appear in `close_epics`. A
child counts only when its status is `closed`. An epic with no
children SHALL NOT appear. A non-epic SHALL NOT appear. A nested
epic SHALL NOT appear until its own children are closed, so a child
epic is listed before its parent becomes eligible. The conductor
SHALL run `bd epic close-eligible --reason "all child tasks closed"`
and SHALL re-observe without counting a wave, before the next stage
or a halt. A dry-run SHALL print the ids and SHALL NOT close.
`--no-beads` and `--until fold` SHALL NOT list `close_epics`.
Listing an epic SHALL NOT change `next`.

#### Scenario: Last closed child makes the epic eligible

- GIVEN epic `bazaar-ep` has children `bazaar-ep.1` and `bazaar-ep.2`, both `closed`
- AND `--until roll`
- WHEN `run.py` observes
- THEN `close_epics` is `["bazaar-ep"]`

#### Scenario: An open child keeps the epic open

- GIVEN epic `bazaar-ep` has one `closed` child and one `open` child
- WHEN `run.py` observes
- THEN `close_epics` does not include `bazaar-ep`

#### Scenario: A childless epic stays open

- GIVEN an open epic with no children
- WHEN `run.py` observes
- THEN `close_epics` does not include it
- AND `next` is not `intend`

#### Scenario: A nested epic closes from the inside

- GIVEN epic `bazaar-parent` has one child epic `bazaar-child`
- AND `bazaar-child` has one `closed` task and is still open
- WHEN `run.py` observes
- THEN `close_epics` is `["bazaar-child"]`
- AND `close_epics` does not include `bazaar-parent`

### Requirement: until ask is a roll that stops on elicitation

`--until ask` SHALL use the same observe table as `--until roll`.
It SHALL stop (`next` null) on the first elicitation: PENDING →
`stop: ask`; an ASK box → `stop: ask`; an open owed box matching
EYES / by-eye / human-verify → `stop: eyes`. A stage SHALL raise
an elicitation on that face (JSON `ask` / `eyes`, or such an owed
box). The `eyes` halt SHALL print YOUR EYES and a Next command
taken from `Next: …` on the box (else `/status`). It SHALL NOT
invent an `/ask` verb or a fourth store.

`--until roll` SHALL not stop on ASK or PENDING. It SHALL keep
those ids on the card and SHALL continue unrelated dispatchable
work. It SHALL halt with `stop: eyes` when the pick is an EYES
id, leftover beads would skip past a look, or the board is
otherwise empty with EYES still open. It SHALL NOT flip PENDING
or by-eye boxes.

#### Scenario: Ask stops while work remains

- GIVEN `--until ask`, READY `add-x`, and PENDING `add-y`
- WHEN `run.py` observes
- THEN `stop` is `ask` (or activation-class)
- AND `next` is not `act`

#### Scenario: Ask without elicitation rolls

- GIVEN `--until ask`, no PENDING, no ask ids, and an unblocked
  bead titled `add-tatastu-host: …` with no change dir
- WHEN `run.py` observes
- THEN `next` is `change` and `focus` is `add-tatastu-host`

#### Scenario: Roll keeps the morning list

- GIVEN `--until roll`, PENDING `add-y`, and READY `add-x`
- WHEN `run.py` observes
- THEN `next` is `act` and `focus` is `add-x`
- AND `add-y` is listed under `ask` or `waiting`

#### Scenario: Wait on EYES is stop eyes

- GIVEN `--until ask` and an open EYES box on `add-x`, no PENDING
- WHEN `run.py` observes
- THEN `stop` is `eyes` and `next` is null
- AND the card names YOUR EYES and a Next command

#### Scenario: Roll does not skip past EYES into leftover beads

- GIVEN `--until roll`, an open EYES box on `add-x`, and an
  unblocked leftover task bead
- WHEN `run.py` observes
- THEN `stop` is `eyes` and `next` is not `intend`

### Requirement: a walk that leaves ready work names steer

A roll that stops `empty` or `skipped` with ready work still listed,
and with no ask and no owed advise, SHALL print a `STEER` block naming
those change-ids. The human verb for that work SHALL be `steer` when
the open acceptance is outside the accepted contract. The card SHALL
NOT tell the owner only to `/run` or close that same bead. A roll that
is still walking SHALL name PENDING and ASK ids under `STEER` as
decisions this walk will not make. `--until fold` SHALL NOT print that
block just because implement work remains.

#### Scenario: Skipped ready work says steer

- GIVEN `--until roll`, READY `add-blob-distribution-qualification`,
  and that id passed to `--skip`
- AND an open bead titled `add-blob-distribution-qualification` blocks
  another bead
- WHEN `run.py` observes
- THEN `stop` is `empty`
- AND the card prints `STEER` naming `add-blob-distribution-qualification`
- AND the unblock line for that bead says `steer`, not only `run or close`

#### Scenario: Pending work is named while the walk continues

- GIVEN `--until roll`, READY `add-x`, and PENDING `add-y`
- WHEN `run.py` observes
- THEN `next` is `act` and `focus` is `add-x`
- AND the card prints `STEER` naming `add-y`

### Requirement: second-family advise is spawned, not parked

When `next` is `advise`, `run` SHALL assign an executable
`architecture-review` route whose vendor family differs from the change author
unless the human explicitly selected a reader. It SHALL spawn that reader,
wait for the wave, and re-observe. It SHALL NOT halt or punt while a different-
family reader is executable. An infra-red spawn SHALL update model health and
retry according to bounded fallback; it SHALL NOT manufacture a verdict.

#### Scenario: Claude author uses another family

- GIVEN Claude authored an architecture change
- WHEN automatic advise assignment runs
- THEN it skips Fable and Opus and selects executable Astra, otherwise Grok 4.7

#### Scenario: Codex author uses Grok

- GIVEN Codex authored an architecture change
- WHEN automatic advise assignment runs
- THEN it selects Grok 4.7 when executable
- AND it does not select Fable

#### Scenario: Grok driver reviews with Astra

- GIVEN Grok edited the architecture draft
- WHEN ordinary `vary-reader` runs, including after Astra accepted
- THEN the reader is Astra
- AND a high blast selects Fable 5.2

### Requirement: run operator flags

Bare `/run` SHALL use the roll walk. `--interrupt` SHALL use that
same walk and SHALL stop at the first elicitation (ASK box, PENDING,
EYES / by-eye / human-verify). `--only fold` SHALL scan fold-legal
inflight and SHALL not `act`. `--no-fold` SHALL skip fold picks.
`--no-beads` SHALL skip bead landing and leftover intend. Combined
`--no-fold --no-beads` SHALL match `--until empty`. `--until` tokens
SHALL remain aliases for one release (`roll` is a no-op for the
default). `--autonomous` SHALL NOT change the observe walk. It
SHALL skip the steer pause. `--until
activation` SHALL NOT be required; PENDING is an elicitation.

#### Scenario: Interrupt stops while work remains

- GIVEN `--interrupt`, READY `add-x`, and PENDING `add-y`
- WHEN `run.py` observes
- THEN `stop` is `ask`
- AND `next` is not `act`

#### Scenario: Only fold

- GIVEN `--only fold`, no scope, and fold-legal `add-x`
- WHEN `run.py` observes
- THEN `next` is `fold` and `focus` is `add-x`

#### Scenario: No-fold no-beads is empty walk

- GIVEN `--no-fold --no-beads` and fold-legal `add-x` with no other
  dispatchable work
- WHEN `run.py` observes
- THEN `next` is not `fold`
### Requirement: wait and tidy are the operator names

`--wait` SHALL be desk mode: the roll walk, stopping at the first
elicitation. `--tidy` SHALL scan fold-legal inflight and SHALL not
`act`. `--interrupt` SHALL be an alias of `--wait`. `--only fold`
SHALL be an alias of `--tidy`. The observe verb SHALL be `status`.
`ready` SHALL remain an alias of `status`.

#### Scenario: Wait stops while work remains

- GIVEN `--wait`, READY `add-x`, and PENDING `add-y`
- WHEN `run.py` observes
- THEN `stop` is `ask`
- AND `next` is not `act`

#### Scenario: Tidy is fold-only

- GIVEN `--tidy`, no scope, and fold-legal `add-x`
- WHEN `run.py` observes
- THEN `next` is `fold` and `focus` is `add-x`

### Requirement: demo is the human trying the iteration

`demo` SHALL present a journey so the human can try a landed act.
Slice one is the **internal** ring only. Journey source SHALL be the
change's proposal `User journey & surfaces` section and/or the Next
command on its owed boxes. The change dir SHALL be
`openspec/changes/<id>/` if present, else
`openspec/changes/archive/*-<id>/`. Slice one SHALL NOT be a fold
gate; the fold predicate stays the single rule from
`update-run-ooda`. Bare `/run` MAY fold the change first. Residue
SHALL be at most a bead comment or a signed result with
`permission: read`. It SHALL NOT write `demo.md`, mint an owed box,
or add a `demo` token to the EYES / by-eye / human-verify vocabulary
(`run.py` `EYES_RE`). It SHALL NOT deploy, fold, implement leftover
tasks, or flip an EYES / by-eye / human-verify box. It SHALL NOT be
staging or production. Mesoteric (staging) and exoteric (production)
rings SHALL be named as later, not built in this requirement. Not
every act owes a demo.

#### Scenario: After act, before fold

- GIVEN a landed `act` on `add-run-wave-workflow` and Duke says
  `/demo`
- WHEN `demo` runs
- THEN he is given a journey to try the wave (e.g. `/run`)
- AND no EYES box is checked
- AND no deploy ran

#### Scenario: Demo does not deploy

- GIVEN `/demo` on a kernel change with no host
- WHEN the skill runs
- THEN it does not ssh, publish, or unpark a P1 host

#### Scenario: Demo invents no tracker

- GIVEN a proposal stores demo state in `openspec/changes/<id>/demo.md`,
  a new owed box, or an EYES / by-eye / human-verify token
- WHEN it is reviewed
- THEN it is rejected against this requirement

#### Scenario: Demo resolves archive

- GIVEN `add-run-wave-workflow` has been folded to
  `openspec/changes/archive/*-add-run-wave-workflow/`
- WHEN `/demo add-run-wave-workflow` runs
- THEN the journey is read from the archived proposal and/or the
  Next command on its owed boxes
- AND demo does not print Empty

#### Scenario: Empty — nothing landed to try

- GIVEN no inflight `openspec/changes/<id>/` and no
  `openspec/changes/archive/*-<id>/` for the named id (and no
  current intend DAG landing)
- WHEN `/demo` runs
- THEN it prints `/status` and stops
- AND it writes no box, no `demo.md`, and does not fold

#### Scenario: Demo is not a fold gate

- GIVEN a fold-legal ACTIVE BUILD change
- WHEN bare `/run` walks `--until roll`
- THEN fold may run before anyone types `/demo`
- AND that is legal for this slice

### Requirement: A refusal names the outside project

When `change`, `act`, or `run` refuses to activate a node or flip its banner, and that node has a recorded outside wait, review, internal lock, or deferred item, the reply SHALL start with the stdout of `plugins/intention/skills/status/scripts/refusal.py` for that node and action. The reply SHALL NOT replace that stdout with a fresh account of the same waits.

The printer SHALL read dependency edges from a beads export. An outside wait SHALL be an open bead of the same issue type as the node, labeled `outside`, blocking the node, whose description names `project:`, `external: external:<project>:<capability>`, and an optional `blocks:` list. The card line SHALL show the project, the bead title, the local bead id, and that `external:` id. An `upstream:` line in the description SHALL be printed when present and SHALL NOT be invented when absent.

A human gate that blocks a task SHALL print under Review with its reason. An epic SHALL record that review as a same-type bead labeled `review`, because a gate issue cannot block an epic. A same-type blocker labeled `internal`, and a same-type bead labeled `deferred` with no blocks edge, SHALL print under Separate.

A row whose `blocks:` list does not include the refused action SHALL print under Separate. An empty `blocks:` SHALL refuse activation of the node. The printer SHALL NOT flip a banner, close a bead, or decide that the verb must refuse.

`status` Blocked and `map` waiting lines SHALL use the same outside and review rows for those beads. `bd ready` on this beads version SHALL NOT be treated as proof that an `external:` edge is clear. The ready edge SHALL be the local bead.

When the export cannot be read, the printer SHALL say the record could not be read and SHALL name no project. When the node has no recorded wait, the printer SHALL say that no outside wait is recorded.

#### Scenario: Live activation lists the other projects

- GIVEN node `gwk` blocked by four same-type `outside` beads for identikey-protocol, Tokenator, Mjolnir, and IKEYW, each with an `external:` id and `blocks: live-execute`
- AND a human gate whose reason is an independent security review
- AND an `internal` blocker and a `deferred` bead
- WHEN activation of live-execute is refused
- THEN the card lists those four projects with their bead ids and `external:` ids under Outside
- AND the review is not described as a repository
- AND the internal lock and the deferred item are under Separate
- AND the card says this refusal does not unlock live-execute

#### Scenario: A different action is not blamed on those projects

- GIVEN the outside beads in the previous scenario name `blocks: live-execute`
- WHEN the refused action is `banner-flip`
- THEN those four rows print under Separate
- AND they are not the Outside cause of the banner refusal

#### Scenario: The next refusal reprints the card

- GIVEN the card has already been printed for `gwk` and live-execute
- WHEN a later turn refuses the same node and action
- THEN the stdout is the same card
- AND the reply does not add a second explanation of those projects

#### Scenario: An unreadable record names no project

- GIVEN beads export fails for the node
- WHEN the printer runs
- THEN the line says the record could not be read
- AND no project name appears

#### Scenario: Status shows the same outside row

- GIVEN `status` lists the node under Blocked because an `outside` bead blocks it
- WHEN the board prints
- THEN that line names the project, the local bead, and the `external:` id

### Requirement: shape precedes intend

`shape` SHALL be a conversation with the human, held before there is
an intention to split, that ends in one document under `docs/shapes/`.
The document SHALL mark every statement Decided, Direction, or Open.
Decided SHALL be only what the human said, with the date. A
recommendation from the agent SHALL NOT be marked Decided. The document
SHALL carry a journey matrix with one row per situation and a state for
each row. `shape` SHALL NOT write a DAG, create beads, scaffold or
revise a change, write SHALLs, or implement. It MAY record the human's
answer to an open question held by an in-flight change, dated and
attributed, where that change keeps such answers, and SHALL NOT revise
that change's contract. An outside fact the agent could not check SHALL
be named unverified in the document.

#### Scenario: A discussion ends in a shape

- GIVEN the human asks to discuss which of several journeys to build
- WHEN `shape` runs and the human asks for the write-up
- THEN one file exists under `docs/shapes/`
- AND every statement in it is marked Decided, Direction, or Open
- AND no change directory, bead, or product path was created or edited

#### Scenario: A recommendation is not a decision

- GIVEN the agent recommended an option and the human did not answer
- WHEN the shape is written
- THEN that option is marked Direction or Open
- AND it is not marked Decided

#### Scenario: An answer is recorded, the contract is not revised

- GIVEN an in-flight change holds an open human question
- AND the human answers it during the conversation
- WHEN `shape` finishes
- THEN the answer is written where that change keeps it, dated and
  attributed to the human, with a pointer to the shape
- AND that change's spec delta and design are unchanged

### Requirement: Evidence for delegated work

Intention dispatchers SHALL put relevant evidence requirements in the assignment
and verify them before accepting the work. They SHALL record reviewed outcomes
by model and effort separately from passive routing health.

#### Scenario: Critical regression test
- GIVEN a critical test passes on the intended behavior
- WHEN a controlled defect leaves it green or fails for an unrelated reason
- THEN the dispatcher requires a stronger test before acceptance

#### Scenario: Architectural inventory
- GIVEN an inventory claims completeness
- WHEN independent source tracing reveals a missing consumer or a different matching rule
- THEN the dispatcher requires a corrected inventory and source citations

#### Scenario: Revised assignment
- GIVEN an initial submission needs correction and its revision succeeds
- WHEN the local report groups assignments by model and effort
- THEN it counts one reviewed assignment, zero first-pass accepts and one revision
