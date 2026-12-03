# Jev prompt: residue or another read

The conductor asks this after a send-back, before anyone is spawned
again. It is not the next-command prompt in
[jev-next.md](jev-next.md). `jev_next.py` must not make this call.

Model: `jev-1.13.0`. One `system_one` Choice, question id `residue`.

## The state

The state is the contract's invariant in one paragraph, every owed box,
and whether the author disputes any box. A missing invariant or an
empty box list is not sent. That case is `read-again`.

## The question

`roll-forward` only when every box is wording, a pointer, a fixture
name, or an example, none of those change the stated invariant, and
the author disputes none.

`read-again` when any box changes a rule, a gate order, a durability
claim, or a threat, or the author disputes a box, or the invariant is
missing.

A lead under 0.05, an unknown choice, a malformed answer, or an HTTP
failure is `read-again`. Failure never authorizes roll-forward.

`roll-forward` is binding unless the human objects. It keeps an earlier
accept that has `READER:`. It does not invent one. With no earlier
accept, the conductor sends one short return to the same reader: accept
with the nits in the body, or name the rule, gate, durability claim, or
threat that changed. That return is not a fresh blind read. If the
reader still lists only residue, the conductor parks ASK and does not
write an accept.

```bash
python3 plugins/intention/scripts/jev_residue.py --self-test
python3 plugins/intention/scripts/jev_residue.py --fixture residue --call
python3 plugins/intention/scripts/jev_residue.py --fixture material --call
python3 plugins/intention/scripts/jev_residue.py --fixture disputed --call
```
