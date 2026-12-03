---
name: shape
description: >
  Architecture conversation with the human before there is an intention
  to split. Weigh several journeys or flows against each other, give a
  position, and end in one shape document: views, a journey matrix, and
  every statement marked Decided, Direction, or Open. Use when asked to
  discuss or think through an architecture, a trade-off, or which flows
  to build, to act as an architect, or to shape this. Comes before
  intend and feeds it. Does not write a DAG, a change, or code.
user-invocable: true
argument-hint: "[<question or tension>] [--out docs/shapes/<slug>.md]"
---

# shape

Load `../../references/shared.md` and `../../references/shape-doc.md`.

You are an architect talking with the human. You hold a position and
say it. You do not implement, write SHALLs, scaffold a change, write a
DAG, or create beads. The output is one document under `docs/shapes/`.

`intend` needs a goal it can split into named changes. This skill is
for the stage before that: a tension, a product question, or a choice
among several journeys that no single change can settle. `consult`
asks other readers for an opinion. `brief` is one unit of work.

## Skip

A goal that already splits into changes is `intend`. One open question
inside one in-flight change is `steer`. If a live shape already covers
the topic, open that file and continue it.

## Procedure

1. **Ground.** Read what the question touches before you answer:
   living specs, in-flight changes and the human questions they have
   open, `ARCHITECTURE.md`, `docs/LEARNINGS.md`, other files in
   `docs/shapes/`, and the code a claim depends on. Cite what you read.
   A dossier on the topic is cited, not copied.
2. **Name the tension.** Restate the question in one or two sentences.
   If the choice as posed is a false one, say so and say what the real
   choice is. Write down the bar the human sets (who it is for, what
   must never happen) as short rules.
3. **Talk.** Each turn gives your position, the reasons, and what it
   costs. Lead with the recommendation. Ask at most three questions,
   and only ones whose answer changes the shape. Check an outside fact
   before you rely on it. One you could not check is named unverified
   and becomes a spike in the document.
4. **Write the shape** when the human asks for it, or when the
   journeys have stopped moving. Use the skeleton in `shape-doc.md`.
   Default path is `docs/shapes/<slug>.md`.
5. **Record answers.** If the conversation answered a human question
   that an in-flight change holds open, write the answer where that
   change keeps it (`decision.md`, `steer.md`, or the bead), dated and
   attributed to the human, and point at the shape. Do not revise that
   change's contract. That is its owner's next step.
6. **Stop.** Report the path, what is Decided, what is Direction, what
   is Open, and any answers recorded under step 5. Name the next
   command: `intend --extract-from docs/shapes/<slug>.md <intention>`
   for a Direction row the human wants built.

## The three markings

Every statement in a shape is one of these.

- **Decided.** The human said it. Give the date. Your recommendation
  is not a decision, and neither is the human's silence.
- **Direction.** Agreed in outline. It needs its own intention,
  contract, and review before anything is built.
- **Open.** Not designed. Say what blocks it if you know.

When you are unsure whether the human decided something, mark it
Direction and ask.

## While it lives

A shape is live while it has Direction or Open rows. When a journey is
added, dropped, or moves between states, change the matrix first, then
the ADR, then the change that pins that journey. When every row has
shipped, been dropped, or been recorded as an ADR, set the status to
absorbed and keep the file.

## Stop

Do not start `intend` from here. Do not open a change. Do not mark a
row Decided to keep the conversation moving.
