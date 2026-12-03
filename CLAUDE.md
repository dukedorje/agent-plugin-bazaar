# Agent Plugin Bazaar

A marketplace of Claude Code plugins — skills, agents, and MCP integrations.

## Repository Structure

```
.claude-plugin/marketplace.json   # Marketplace registry (versions must match plugin.json)
plugins/
  morphist-tools/                 # Consolidated toolkit: sprint planning, PRD, research
    .claude-plugin/plugin.json
    agents/                       # Auto-discovered agent definitions
    skills/                       # Skills that exist on disk (see Skills Reference)
    templates/                    # Shared templates for sprint planning
validate.sh                       # Pre-flight validation script
```

## Releasing

Use `/release` to handle version bumps, validation, tagging, and GitHub releases. The release process is defined in `.release.json`.

```bash
/release minor          # New skills, features
/release patch          # Bug fixes, wording
/release major          # Breaking changes
/release --dry-run minor  # Preview first
```

## Validation

```bash
./validate.sh                    # Validate all plugins
./validate.sh morphist-tools     # Validate a specific plugin
```

Checks:
- plugin.json validity and required fields
- Skill SKILL.md frontmatter (name, description)
- Agent .md frontmatter (name, description)
- Version consistency between plugin.json and marketplace.json

## Plugin Development

### Testing locally (without publishing)

```bash
claude --plugin-dir ./plugins/morphist-tools
```

This loads the plugin from source. The local copy takes precedence over any installed marketplace version. Use `/reload-plugins` inside the session to pick up changes without restarting.

### Adding a new skill

1. Create `plugins/morphist-tools/skills/<skill-name>/SKILL.md` with frontmatter
2. If the skill needs custom agents, add them to `plugins/morphist-tools/agents/`
3. Bump version and run `./validate.sh`

## Design Principles

### Progressive Disclosure & Context Efficiency

Skills should be **small, single-purpose, and focused**. Avoid monolithic skill prompts that try to orchestrate everything in one context window. Instead:

- **Thin dispatchers over monoliths**: Orchestration skills should read state, determine what to do next, and delegate to agents — not embed full agent prompts inline. Each agent runs in its own context window.
- **Pass file paths, not file contents**: When dispatching agents, pass the path to read rather than injecting the full content into the prompt. Agents can read files themselves. This saves thousands of tokens from the orchestrator's context.
- **Extract reusable concerns into separate skills**: If a skill contains an inline sub-workflow (verification, blocker triage, review), extract it into its own skill that can be invoked independently. This enables progressive disclosure — users see only the skills they need.
- **Do not add an execution engine**: Parallelism and persistence belong to intention `act` and `run`, and to `bd ready`. Morphist-tools owns PRD, vision, research, beads bridges, and the sprint-plan factory. Default loop is `intend`.
- **Default to autonomy**: Elicitation gates should default to `high` severity threshold, not `all`. Most decisions are low-severity and should auto-resolve. Users who want maximum control can opt in with `--stop-at=all`.
- **Context checkpointing**: Long-running skills should checkpoint progress after each major unit of work so that resume is seamless if the context window is exhausted.

### Execution

Morphist-tools does not dispatch work.

- **Morphist-tools owns**: Sprint planning, PRDs, vision, research, spikes, retrospectives — the *what* and *why*
- **Intention and beads own**: Dispatch, status, and the record of what landed — the *how*
- **Integration point**: `sprint-plan` stops at architecture. `intend` splits that change into nodes. Execution is `bd ready` and intention `act` / `run`

## Sprint Artifact Layout

`/sprint-plan` is **PARKED**. Do not create `.omc/sprint-plan/` or
`docs/sprints/`. Default loop is `intend` → beads → `openspec/changes/`.

`.omc/` is disabled in this repo (Claude and Grok). Do not write briefs,
intends, packets, or project memory there. Use `bd` and `docs/`.

## Conventions

- Skills dispatch plugin agents via `subagent_type="morphist-tools:<agent-name>"`
- Agent .md files use YAML frontmatter with `name`, `description`, `model`, and optional `disallowedTools`
- Skill SKILL.md files use YAML frontmatter with `name`, `description`, and optional `user-invocable`, `argument-hint`, `model`
- Do not create `STATE_DIR` / `.omc/`. Sprint-plan is parked.
- Do not spawn `oh-my-claudecode`. Intention routes work through packets and `bd`. `review-fix` still names those agent types; that skill is stale until it is rewritten.
- **Final-message contract**: a subagent's final message is the ONLY thing returned to the orchestrator that spawned it — mid-run turns and tool calls are invisible to the caller. Every dispatch prompt must therefore end by instructing the agent to put the complete deliverable in its final message (or, for agents whose work product is files on disk, the exact file paths plus a status summary) — never a bare sign-off like "Done" or "see above".

## Skills Reference

Only skills that exist on disk. Dropped 2026-07-28 names are in
`plugins/morphist-tools/CONVENTIONS.md`, not here.

### intention (default loop)

| Skill | Description |
|-------|-------------|
| `shape` | Before `intend`: architecture conversation with the human, ending in `docs/shapes/<slug>.md` (views, journey matrix, Decided / Direction / Open). No DAG, no change, no code. `intend --extract-from <shape>` reads it |
| `intend` | Observe, orient, split a DAG. Default next is `steer`. `--ask` / “run it by me”: show the plan, do not act. “Activate this set” records a campaign grant. `--go` / `--autonomous` skip the steer pause |
| `steer` | Decision briefing, then menus with recommended, skip. Default after intend, before change |
| `change` | OpenSpec-lite proposal + deltas |
| `advise` | Read-only review-pair; accept / send-back (notes in the body) |
| `act` | Packet, focused verify, commit-on-red |
| `demo` | Try a landed act (internal ring). Halt. Not EYES, not fold |
| `fold` | Living spec + archive. Designated folder is Opus 5; may spawn in the background |
| `status` | Board: READY / PENDING / ASK / EYES / PUNT / beads / parked. `/ready` is an alias |
| `brief` | Disposable one-pager (also shipped in morphist-tools) |
| `debrief` | Expand a finished or failed unit; takeaways; feeds intend. On an intention root: campaign debrief with every delegated decision and how to reverse it; writes LEARNINGS |
| `map` | Intend DAG with live status + decision briefing. `--current <id>` pins this tab’s DAG |
| `run` | Campaign until a stop. Default walks away (roll) and waves when two+ disjoint writes are ready; `--wait` is desk mode; `--tidy` folds; `--autonomous` skips steer pause, does not flip PENDING without a grant; “run it by me” never acts |
| `orchestrate` | Hand off a whole intended DAG. Background builders each run one lane through `run`; the orchestrator decides forks inside the goal, shares facts across lanes, posts DECISION / ARCHITECTURE / REVIEW / BLOCKED notices, then folds, closes the epic, runs a docs pass, and debriefs |
| `setup` | Ready a repo: bd, beads init, `node` type, openspec layout, gitignore. Idempotent; `--check` reports only |
| `break` | Adversarial read of a change, design, or landed system. Findings only. Does not accept a review or gate `act` |

Operator how-to: `plugins/intention/README.md`.

### morphist-tools

| Skill | Description |
|-------|-------------|
| `sprint-plan` | **PARKED** — factory through architecture (phases 0–2A), then `intend`. Default planning is `intend`. |
| `prd` | Interactive PRD workshop |
| `vision` | Strategic product vision |
| `ultraresearch` | Multi-agent research swarm |
| `spike` | Smallest empirical test of a hypothesis |
| `sprint-from-beads` | Read a beads corpus into one change and propose intend nodes |
| `verify` | Independent epic completion check |
| `done-validate` | File existence, Dev Agent Record, AC coverage |
| `review-fix` | Validate and fix review findings |
| `retro` | Body-of-work retrospective from the change, beads, git, and optional Conduit chat |
| `release` | Version bump, notes, tag, GitHub release |
