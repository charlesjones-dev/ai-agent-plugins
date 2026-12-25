# Advisory draft template

Fill in every `<...>`. Keep the published part short: a reader wants to know whether they are affected and what to do. Everything under "Private notes" stays in the local file.

```markdown
# <Component>: <what an attacker can do, in under 12 words>

- **Severity:** <Critical, High, Medium or Low>
- **Weakness:** <CWE-000 and its name>
- **Package:** <ecosystem and name>
- **Affected versions:** <range, such as >= 2.1.0, < 2.4.3>
- **Patched versions:** <versions>
- **CVE:** <none yet, requested, or the ID>

## Impact
<Who can do what to whom, and what they need first. Say which setups aren't affected.>

## Patches
<The fixed versions, and anything to do after upgrading, such as rotating a key.>

## Workarounds
<A setting or rule that blocks the attack, tested. Or: "None. Upgrade.">

## How to tell if you were affected
<A log line, a setting or a query. Leave this out if there is nothing useful.>

## Credits
<Reporter, the way they asked to be named. Or leave this out.>

---

## Private notes (don't publish)

- **Report:** <source and date, or the audit finding's ID>
- **Verdict and evidence:** <path:line trace, and what was tried to disprove it>
- **Introduced in:** <commit and release, and how sure that is>
- **Same cause elsewhere:** <searched, found>
- **Regression test:** <path>
- **Fix:** <branch, backports still to do>
- **Severity reasoning:** <why this level, and the nearest alternative>

### Disclosure plan
| Step | Date | Who | Done |
|---|---|---|---|
```
