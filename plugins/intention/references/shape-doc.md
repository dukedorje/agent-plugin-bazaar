# shape output

Written by `shape` to `docs/shapes/<slug>.md`. Read by `intend
--extract-from`. A shape chooses among journeys. It does not pin bytes,
scenarios, or tests, and SHALLs do not live here.

```markdown
# <topic>: <the parts in play>

**Status:** Shape, live | absorbed. <date>. Written from a discussion
between <human> and <model>. It sits above the OpenSpec changes: it
chooses among journeys, and the changes pin the contract of each one.

Each statement is one of three kinds, and is marked:

- **Decided**: <human> said it on <date>.
- **Direction**: agreed in outline; needs its own intention, contract,
  and review before anything is built.
- **Open**: not designed.

Companions: <living specs, ADRs, in-flight changes, dossier>

## 1. The bar
Who this is for and what must never happen, as two to five rules.
Mark each Decided or Direction.

## 2. Views
The pictures this topic needs, and no others. Usual ones:

- **Map.** The parties, which of them are ours, and how each link
  between them is secured or owned. One diagram, then one table with a
  row per link and its state.
- **Ladder.** When authority, keys, or roles are in play: who may do
  what, and who may not. One diagram, one table.

## 3. Journey matrix
| # | Situation | Mechanism | What the person does | Guarantee | State |
One row per situation a person can be in. Number the rows (J1, J2).
State is one of: shipped, first release, Direction, Open, not offered.
A row that is not offered says so and gives the reason.

## 4. The journeys
One sequence diagram per row the matrix selects, with one paragraph.
No diagram for a row that is Open or not offered. Name the change that
holds the contract when one exists.

## 5. Open
Numbered. What is not designed, what blocks it, and what must not be
done in the meantime.

## 6. What this changes in work in flight
Each in-flight change, bead, or steer this shape affects, and how.
Answers recorded for a change's open human question are listed here.

## 7. How to use this shape
The lifecycle rule from the skill, in three or four lines.
```

## Rules

- Diagrams are Mermaid in the file. A diagram shows a mechanism the
  text then relies on. It is not decoration.
- An outside fact carries its source and the date it was checked, or
  it is named unverified and listed in Open as a spike.
- The matrix is the part `intend` reads first. Keep it true.
- Decided needs the human and a date. Nothing else earns that word.

## What `intend --extract-from <shape>` takes from it

| Marking | Becomes in the DAG |
|---|---|
| Decided | A constraint or a non-goal. The DAG may not contradict it. |
| Direction | A candidate node, for the rows the intention names. |
| Open | A question for steer, or a spike. Not a build node. |

The intention cites the shape path. The shape is not consumed. Other
intentions may be extracted from it later.
