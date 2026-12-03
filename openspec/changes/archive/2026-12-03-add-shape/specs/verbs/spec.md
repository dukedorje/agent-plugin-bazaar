## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: intend extract-from named items
<!-- base: 24a22a692b835b3495a6256af0bef02d33c00f85 openspec/specs/verbs/spec.md -->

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
