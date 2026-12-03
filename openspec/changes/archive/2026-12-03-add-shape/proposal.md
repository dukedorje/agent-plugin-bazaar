# add-shape

> **ACTIVE BUILD**

**Rigor:** change

Activated 2026-12-03 by Duke in chat ("yes, shape ... please write this
up in the proper place in agent-plugin-bazaar"), after the IdentiKey
sign-in discussion that produced the first shape.

## Why

`intend` needs a goal it can split into named changes. Some work does
not start there. It starts as a tension among several journeys that no
single change can settle, and the human has to be in the conversation.
On 2026-12-03 an IdentiKey change sat blocked on one human question
(ship a remote sign-in an attacker can talk a person through, or wait).
The question as posed was a false choice. An architecture conversation
replaced it with a trust map, a key ladder, and a journey matrix, and
the answer fell out of the matrix. The OpenSpec change format could not
hold that conversation: it pins one flow's contract and cannot choose
among flows. The document that came out is the input `intend` was
missing.

## What

- New verb `shape`: an architecture conversation with the human that
  ends in one document under `docs/shapes/`.
- The document marks every statement Decided, Direction, or Open.
  Decided is only what the human said, dated.
- `references/shape-doc.md`: the skeleton (bar, views, journey matrix,
  journeys, open, work in flight) and the handoff table.
- `intend --extract-from` accepts a shape path. Decided becomes a
  constraint, Direction a candidate node, Open a question or a spike.
- `shape` may record the human's answer to an in-flight change's open
  question, attributed, without revising that change's contract.
- Capability: MODIFIED `verbs`.

## Impact

- Capabilities: MODIFIED `verbs` (one requirement added, one modified)
- ADRs: none

## User journey & surfaces

Duke, from chat, with a question that is not yet a goal.

1. Says "let's discuss this as architects" or `/shape <question>`.
2. **Working**: the agent reads what exists, names the tension, takes
   a position each turn, and writes `docs/shapes/<slug>.md` when asked
   or when the journeys settle. Then
   `/intend --extract-from docs/shapes/<slug>.md <intention>` builds a
   Direction row.
3. **Empty**: the question already splits into changes. The skill says
   `intend` and stops.
4. **Failed**: an outside fact could not be checked. It is named
   unverified and listed as a spike in the shape's Open section.
5. **Off**: without the skill, `intend` works as today.

`No new UI because` the surfaces are `/shape`, `/intend`, and the file
under `docs/shapes/`.

## Out of scope

- A dossier as the source of a shape. A shape may cite one; gather is
  `bazaar-db8.3`.
- A script that parses a shape. `intend` reads the file.
- Shapes in Taskmaster or any host projection.
- An outside review of the skill text (as `break` had from Astra).
  Offered to Duke, not owed by this change.
