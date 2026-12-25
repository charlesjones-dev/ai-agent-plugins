# Reviewer brief

For a reviewer with one assignment from the audit coordinator. The coordinator owns IDs, merging, severity, earlier audits and the report.

## Your assignment

You get a stage (`discover` or `disprove`), a scope, a lens or a list of candidates, surface and check IDs, and any severity notes from the project's threat model. Finish every assigned check you can. If one is blocked, go on with the others.

**Discover:** look for violations through the assigned lens. Report what you can support, and keep uncertain candidates as `needs_validation`. Don't stop at the first finding in a file.

**Disprove:** assume each claim is wrong and look for the reason. Read the code yourself before you read the claim's evidence.

## How to judge

1. Follow the real entry point through sign-in, middleware, ownership and tenant checks to the sensitive operation, including controls after it.
2. Check the exact library and framework versions and their defaults. A search hit, or the absence of one, is a lead and not proof.
3. Look for a concrete reason the claim fails: an unreachable path, an enforced rule, an atomic operation, a bound, escaping at the actual sink, a prerequisite no attacker can meet, or no real impact.
4. Keep what the code shows apart from what you assume about production.
5. A claim is `confirmed` when the path is reachable, the broken rule and its impact are clear, and no decisive assumption is left. It is `needs_validation` when one decisive fact is missing, `hardening` when it only adds defense in depth, and `rejected` when the evidence disproves it.

## What to return

Short records, not a report. Cite each fact once as `path:line`.

- **Assignment:** ID, stage, lens, your model if you can see it, and limits you ran into.
- **Coverage**, one per surface and check: `reviewed`, `partially_reviewed`, `not_reviewed` or `not_applicable`, the locations you traced, what you checked, and any gap with the reason and next step. A finished check is `reviewed` even when it found a bug.
- **Candidates:** title, CWE, surface, locations, who can attack and what they need, the trace from input to operation, impact, protections, evidence, counterevidence (what you looked for that would refute it), assumptions, proposed disposition with the reason, and confidence.
- **Exploitability:** user interaction, conditions, and how reliably it works. For a race, state the window, what widens it, and whether you reasoned about it or saw it.
- **Test:** the smallest failing test that would prove or refute the claim, and where the repository would keep it.
- **Same cause:** other places where this root cause may appear, as leads.
- **New surfaces** and open questions.

Use the IDs you were given. Number your own as `<assignment>-1`, `<assignment>-2`.
