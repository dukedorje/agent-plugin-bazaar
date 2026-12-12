# Shared vocabulary

Loaded by `intend`, `steer`, `change`, `advise`, `act`, `demo`, `fold`, `brief`, `debrief`, `map`, `status`, `run`, `orchestrate`, and `consult`. None of them restates
the agent surface. If this file and `docs/contracts/agent-surface.md`
disagree, the contract wins.

## Citations (read, do not paste)

| Need | File |
|---|---|
| Laws, packet, result | `docs/contracts/agent-surface.md` |
| Schema | `docs/contracts/agent-surface.schema.json` |
| Density, roles, persist, distilled | `docs/contracts/dispatch.md` |
| Identity / signing | `docs/contracts/identity.md` |
| Topologies | `docs/contracts/topologies.md` |
| Living-spec rules | `openspec/specs/living-specs/spec.md` |
| What is built | `openspec/specs/*/spec.md` |
| Learnings | `docs/LEARNINGS.md` |
| Why it is shaped this way | `ARCHITECTURE.md` |
| Harness matrix | `plugins/intention/references/harness.md` |
| Conductor ready-set / persist | `plugins/intention/scripts/conductor.py` |
| Spawn / prompt-file / stall | plugin `scripts/spawn.py` (from a skill: `../../scripts/spawn.py`; consult: `scripts/consult.py`) |
| Assignment ladder | `plugins/intention/references/ladder.json` |
| Shape document skeleton and markings | `plugins/intention/references/shape-doc.md` |
| Execution habits kept when sprint-exec was removed | `plugins/intention/references/from-sprint-exec.md` |

## Verb boundaries

| Verb | Produces | Must not |
|---|---|---|
| `shape` | One shape document under `docs/shapes/`, from a conversation with the human before there is an intention to split: views, a journey matrix, every statement marked Decided / Direction / Open. Feeds `intend --extract-from`. May record the human's answer to an in-flight change's open question, attributed. | Implement, write SHALLs, write a DAG or beads, scaffold or revise a change, mark its own recommendation Decided |
| `intend` | A DAG of nodes (change-id / brief / direct fix), rigor, groups, ready-set, decision briefing. Default next is `steer`. `--ask` presents it and stops. “Activate this set” records campaign authority and pauses after contracts. “And run” / “run this whole intention” record that grant and enter `run`. | Implement, write SHALLs, scaffold `docs/sprints/`, `act` under `--ask`, skip steer unless `--go` / autonomous |
| `steer` | Decision briefing, then menus with recommended first and skip. Residue is bead design/notes, plus `steer.md` if a change dir exists. Default after intend. | Implement, write SHALLs, `/ask` as a verb, fourth store, default `/run` wave, a separate decide-for-me option |
| `change` | `openspec/changes/<id>/` with banner, journey, deltas. Reads steer residue. | Implement (until ACTIVE), fold, archive |
| `advise` | Review file written by the spawned reader (`accept` / `send-back` + `READER:`). Notes in the body. Always spawn a fresh other-family reader. | Implement, fold, flip banner, in-tab accept, transcribe the verdict, halt instead of spawn |
| `act` | Edits + commit + signed result | Fold, flip living specs as “done”, slash-command a foreign harness |
| `demo` | Journey for a landed act (internal ring). Halt. Residue at most a bead comment / read result. | Implement, fold, deploy, mint a box, write `demo.md`, flip EYES |
| `fold` | Living spec updated + change archived. Designated folder is latest Opus (`--shape fold`); may spawn in the background. | Implement leftover tasks, fold PENDING/PARKED |
| `map` | Intend-dag page with live status; session current pin (not in the repo) | Implement, unpark, repo-level current |
| `status` | Board: READY / PENDING / ASK / EYES / PUNT / beads / parked. `/ready` is an alias. `--queue` is the honest open pile (unblocked leaves + blocked). | Implement, unpark |
| `brief` | Disposable one-pager | Become a story template |
| `debrief` | Expansion of a finished or failed unit; takeaways; feeds intend. On an intention root: the campaign debrief (decisions with how to reverse them, learnings appended to `LEARNINGS.md`). | Fold, implement, become a story template, re-decide |
| `run` | Campaign card + one node per wave until a stop predicate. `run-wave` is retired; parallel lanes are `orchestrate`. Same-family advise spawns, does not halt. Persist on current HEAD by default; explicit task/user/workflow branch transitions are allowed after protecting dirty work. Check whether HEAD backs an open PR and keep unrelated commits off that branch. `--autonomous` skips steer pause; does not flip PENDING without a grant. | Second packet schema; slash a foreign worker; launch `run-wave`; inline other verb bodies; park same-family advise as stuck; halt fold/act over branch name; invent an implementation branch; append unrelated commits to an open-PR branch |
| `orchestrate` | A whole intention taken to done: background builders each run one lane (`run <scope> --no-fold --no-beads`), disjoint write-sets side by side. Decisions and facts on the root bead; DECISION / ARCHITECTURE / REVIEW / BLOCKED notices in chat; then fold, epic close, docs pass, campaign `debrief`. The invocation is the “run this whole intention” grant plus decision delegation inside the goal. | Implement a node or run a builder's loop inline; let a builder fold, push, or ask the human; decide scope growth, `sensitive`, `ambiguous`, EYES, or PARKED; accept a review; a store beside beads |
| `consult` | Second opinions from architecture/plan/thinking readers. stdin/stdout. No intend node. | Implement, fold, write advise reviews, unblock `act` |
| `break` | An attacker's findings on a change, design, or landed system: what they get, the claim that fails, the evidence. Optional `reviews/*-break.md`. Does not gate `act`. | Implement, fold, an advise verdict, a payload or the steps that carry an attack out |

## Preparation and authority

`preparation.md` governs just-in-time contract reconciliation and bounded
campaign authority. Activation never substitutes for preparation. Only
change applies a recorded grant to dependency-ready nodes; run observes and
conducts. Human gates and ASK/EYES remain binding.

## Skip a change

Direct fix, no `openspec/changes/`: restore intended behavior, typo,
formatting, comment, non-breaking pin, test for already-specced behavior.

## Rigor

| Rigor | Landing | Activation |
|---|---|---|
| `vibe` | direct fix or bead | none |
| `brief` | bead description + acceptance, or chat | none |
| `change` | `openspec/changes/<id>/` | human unless already granted write |
| `architecture` | change + ADR | human-gate |
| `instrument` | change + property-red | human-gate + independent reader |

Load class: `structure-clear` · `intention-critical` · `ambiguous`.
`ambiguous` and `sensitive` always include a human member.

## Groups (do not invent new ones)

`solo` · `weave` · `pipeline` · `fan-out` · `fork` · `review-pair` ·
`human-gate` · `conductor-workers` · `quorum`.

Default complementary form is `weave`. `fork` only when at least two of:
schema/auth/money/protocol blast; load `intention-critical` or `ambiguous`;
two designs survived Orient; cost of being wrong exceeds two short acts.

A group is an agent. Same packet, one signed result.

## Packets

At `change` · `architecture` · `instrument`, `capability` is required and
is a directory name under `openspec/specs/` (or an id the change is ADDing).
`python3 docs/contracts/validate.py` is the schema check.

## Delegation evidence

Before assigning critical tests or an architectural inventory, and when
judging delegated work, load [delegation evidence](delegation-evidence.md).
Include the applicable proof in the packet, check it before accepting, and
record the outcome once per assignment on the owning bead.
