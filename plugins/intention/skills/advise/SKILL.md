---
name: advise
description: >
  Fresh-context read-only review of an in-flight change. Verdict accept
  or send-back. Notes in the body. Never accept in the author tab.
  Use after change, before act, on architecture or instrument work, or
  when asked to advise / review the plan / architecture pass.
user-invocable: true
argument-hint: "<change-id>"
---

# advise

Load `../../references/shared.md`. You are the **conductor** of a
reader, not the reader. You do not implement. You do not fold. You
do not flip the change banner. You do **not** write
`reviews/*-advise.md` with `accept` in this conversation.

No change on the board? Use `consult` (second opinion). This skill
gates an in-flight change.

```
intend → steer → change → advise → act → fold
              ↖ amend ↙
```

## Skip

PARKED → stop. PENDING may be read, but an `accept` does **not**
unblock `act` until the banner is `ACTIVE BUILD`.

## Same-tab is not advise

This session, if it authored the change, may write
`openspec/changes/<id>/notes/self-critique.md` (disclosure). That
file MUST NOT contain `**ADVISE:**`. Human pick chooses **which
reader to spawn**, not “this conversation may accept.” Grok-on-Grok
or Claude-on-Claude in one thread is asking yourself.

## Revised contracts

An unchecked `Fresh advise after preparation` task invalidates historical
acceptance. Review the current reconciled contract in a new reader session.
Only that fresh accepting reader checks this task, recording the contract
reference in its review; send-back or infra-red leaves it open. Never clear
unrelated ASK/EYES work.

## Procedure

1. **Target.** Change-id from the user, or `change_id` on a packet.
   Open `openspec/changes/<id>/` (not `archive/`).
2. **Assign.** Supply the recorded author harness/family/vendor explicitly
   (this session if you wrote it; else the packet / review identity).
   Resolve a reader that is **not** that family:

   `python3 <this-skill-dir>/../../scripts/ladder.py vary-reader --permission write --author-family <author> --openspec openspec --change-dir openspec/changes/<id>`

   Load `../../references/reviewers.md`. Pass `--blast` only for schema,
   deletion, protocol, or durability (Fable 5.2, medium effort), or
   `hardest` (Fable effort high). Do not pass `--blast high`. Ordinary
   reads are Astra at medium effort and do not rotate. A send-back on this change returns to that
   `READER`. `assign` without `vary-reader` is the fallback list only.

   Run `ladder.py show` / `assign`: configured, executable, and health
   are separate. API-only OpenAI chat cannot write a review file.
   Unknown health remains usable; degraded routes are automatically skipped.
   On infra-red, pass `--after <route-id> --fallback-hops <completed hops>`
   and carry the returned `fallback_hops` into the next attempt. Stop after
   two automatic hops. The launcher records passive infrastructure evidence.

   Human pick (`--who` / `--id`) selects the spawned reader. It
   does not waive isolation.

   Eligible order stays Astra, then Grok, then Fable, then Opus.
   Ordinary varying picks Astra. Claude authors skip Fable and Opus;
   Codex authors skip Astra and land on Grok, not Fable. A Grok driver
   keeps Astra for an ordinary read and Fable for a category blast.
   Human picks may override the vendor boundary and degraded health with
   a warning. Optional extra: `--shape plan` consult (Astra, then Opus; Fable on a category blast, effort high only for `--blast hardest`). Plan consult is
   **not** the sole accept.

   If `assign --author-family <author>` finds no executable route:
   park as ASK (`PUNT: second-family advise` on `tasks.md`).
   Never inline. Never fake a send-back. Grok is spawnable when
   `grok` is on PATH (`GROK_BIN`).
3. **Packet a new session.** Reader gets: change id, Why
   (`proposal.md` without the design), living spec paths, cited
   file:line, LEARNINGS lines that name this id. Not this chat.
   Not “we just activated these.” Not `design.md` / `tasks.md`
   in the first brief.

   The packet tells the reader: a nit belongs in the body of an
   accept. A send-back whose boxes are all wording, pointers, fixture
   names, or examples is a failed review. A send-back has to name a
   rule, a gate order, a durability claim, or a threat that changed.

   Packet sets `role: reader` (spawn.py keys the reader brief on
   it; `change_id` alone is an act packet). `constraints.paths` is
   the review dir (and `tasks.md`
   if send-back may add owed boxes or fresh accept must close the
   preparation marker). `permission: write` on
   that write-set only. Codex sandbox is `workspace-write` so
   the reader can persist the file. Consult stays read-only.

   `python3 <this-skill-dir>/../../scripts/spawn.py stage` +
   `spawn.py run --adapter <harness>`.
   Do not use cwd `plugins/intention/scripts/`.
   Claude → `claude -p` (stdin). Codex → `codex exec -`.
   No CLI + `OPENAI_API_KEY` → `--adapter openai` (HTTP cannot
   write files — last-resort harvest only). Never a Codex
   slash. `run` waits this wave.
4. **Blind pass (in the reader packet).** Order the reader must
   follow: Why + living spec + cited code → 10-line independent
   take (what they would pin, refuse, one tradeoff) → **then**
   open `design.md` / `tasks.md` → compare. Steelman against
   that take. The take is **concerns the author must have
   answered**, not a competing design.
5. **The reader writes the review.** Not this tab. After spawn,
   check `openspec/changes/<id>/reviews/<YYYY-MM-DD>-advise.md`
   exists with:

   ```
   > **ADVISE:** accept
   > **READER:** <route-id>
   > **SPAWN:** <spawn-dir>
   ```

   or `send-back`. Notes in the body. Do not write
   `accept-with-nits`. Do not transcribe or edit the verdict.
   Missing file after a green spawn is infra — retry once, then
   ASK. HTTP OpenAI fallback may harvest only if there is no
   CLI.

   `ready.py` / `advise_status.py` **ignore** an `accept` that
   has no `READER:` line. Same-tab accept does not unblock `act`.
6. **Send-back** adds owed boxes on `tasks.md` (reader writes
   those too). Does not flip the banner. **Accept** (with
   `READER:`) unblocks `act`.
7. **Eject.** Before another reader is spawned, classify the owed
   boxes. Run `scripts/jev_residue.py --call` with the invariant,
   every box, and any box the author disputes.
   `scripts/jev_next.py` does not make this call. A flat lead, a
   malformed answer, a missing invariant, or an HTTP failure is
   `read-again`. Failure never rolls forward.

   - `read-again` is material: same reader, one more read. Two
     material send-backs may be amended and re-read. The third is
     not spawned. Park ASK as `PUNT: material cap`. The human
     decides the disagreement. Wording on which both sides agree is
     residue, not a third read.
   - `roll-forward` is binding unless the human objects. It keeps an
     earlier accept that has `READER:`. The author applies the boxes,
     appends `applied, not re-read` under that accept, and does not
     add `Fresh advise after preparation`. The conductor writes
     `> **RESIDUE:** closed` in the first 40 lines of the send-back
     file. `needs_advise` then stays clear. The conductor does not
     write `**ADVISE:** accept`.
   - `roll-forward` with no earlier accept does not invent one. One
     short return goes to the same reader: accept with the nits in
     the body, or name the rule, gate, durability claim, or threat
     that changed. That return is not a fresh blind read and does
     not reset the material cap. If the reader still lists only
     residue, park ASK. Do not write an accept.
   - The author disputing a residue box makes that box material, once.

8. **Signed result:**
   - accept → `disposition: pass`
   - send-back → `disposition: task-red` (not infra)
   - residue closed on top of an earlier accept → `disposition: pass`
9. **Stop.** Do not implement the notes (`change` amends). Do
   not fold. Do not `act`. If `design.md` still has
   `## Unverified hypotheses`, say in one line that `run` spikes
   them before act (`../../references/from-sprint-exec.md`). Leave
   that section out of the reader packet.

**Panel:** `python3 <consult-skill-dir>/scripts/consult.py --panel`
is a second opinion; it
does not unblock `act`. Gating advise is one spawned
other-family reader (or several `--who`, still spawned). Compare
qualitatively; no sole-author accept (ADR-005).

`ready.py` reports `needs_advise` when an ACTIVE BUILD
architecture or instrument change has no accepting advise with
`READER:` (or last is send-back). A send-back marked
`> **RESIDUE:** closed` does not, when an earlier accept has
`READER:`. `act` must not dispatch those write nodes until that
accept lands.
