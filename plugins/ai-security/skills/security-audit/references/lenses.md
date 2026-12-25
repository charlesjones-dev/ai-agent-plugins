# Discovery lenses

Each discovery pass uses one lens. Different lenses find different bugs, and repeated runs of the same lens find different bugs too, so passes start fresh: give them the inventory and a short carry-over, never the earlier findings.

Record each pass in `passes`, and name it in the `found_by` of every candidate it found.

## `surface`: every entry point

Go through the inventory, one surface and check at a time, with the check catalog in [methodology.md](methodology.md#check-catalog). This pass gives the audit its coverage record.

## `goals`: what an attacker wants, and what must always be true

This pass finds logic and authorization bugs, which don't crash and don't match patterns.

1. **Goals.** From the threat model, or from the code if there is none, write 5 to 9 goals in this project's terms: a named attacker, a named asset and the feature that leads to it. For example "a member of one tenant reads another tenant's invoice". Hunt each one from its entry point.
2. **Rules.** Write down what must always hold, such as "every record is read through its tenant", "a balance never rises on a withdrawal", "a used token never works again" or "the bytes that were checked are the bytes that run". Take them from names, comments, tests and sibling code. For each rule, try to argue from the code that it holds on every path. Where the argument breaks, you have a candidate and its triggering input.
3. **Compare siblings.** When three handlers check ownership and the fourth doesn't, the fourth is the lead.
4. **Try odd values and orders:** negative, zero, huge, repeated, missing, wrong type, out of order, twice at once.

## `attack-surface`: code that shouldn't be reachable

This pass looks for exposure, even where no bug is known. Do the three parts in order.

1. **Reachable by default, used by nothing.** List the options and their shipped defaults. Find code that the default configuration lets a stranger reach although no default feature needs it: debug and status routes, old protocol versions, sample endpoints, unused parsers.
2. **Reachable too early.** List what runs before sign-in, before a user acts, or before a protocol reaches the right state. Flag parsing, state changes, expensive work and sensitive output there. Check what is compared: a client can claim one type and send another.
3. **Options that cancel each other.** List the options that turn a protection on, off or down. For each pair, ask whether turning on the second silently weakens the first. Check settings that are ignored on some paths, deny rules that can never match, and fallbacks that fail open.

Trace each result to the code. Use `hardening` when nothing sensitive is exposed, and `confirmed` when a protection the operator turned on doesn't hold, or when secrets or private data reach a stranger. Propose a gate: move it after sign-in, make it opt-in, or reject the combination at startup.

## `missed`: what the other passes didn't see

Run it last. Start from the coverage record, not the findings. Pick the surfaces with the thinnest evidence, the files nobody traced, the longest functions on sensitive paths and the code that changed most. Read past security fixes in the git log and look for the same mistake nearby.

## `changes` and `recheck`

`changes` reviews a diff and the code around it. `recheck` tests whether an earlier finding still holds. See "Changes mode" in the skill.

---

The attack surface lens follows the three methods in Anthropic's [Using Claude to reduce the attack surface of code](https://www.anthropic.com/research/attack-surface-reduction). The rules step follows the correctness arguments in [Finding logic bugs](https://www.anthropic.com/research/finding-logic-bugs).
