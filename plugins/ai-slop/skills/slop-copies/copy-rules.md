# Copy rules

The checklist for `/slop-copies`. Project rules (CLAUDE.md, AGENTS.md, Cursor rules, the KB, CONTRIBUTING.md) override anything here. The examples are illustrative and mix stacks.

**The test:** if this rule changed tomorrow, how many places would somebody have to find? One is right. More than one is a finding, unless something fails when they miss one.

## What to look for

| Kind | What it looks like |
|---|---|
| Allowed values | The options in a form, the array in a validator, a union type, a database `CHECK`, a `switch`, a label map and an icon map for the same set |
| Limits and prices | A plan's quota in the pricing page, the API and an email. A file size limit in the upload form and the server. A rate limit in code and in deploy config |
| Patterns | One regular expression or format check in the client and the server, or in two services |
| Business rules | "The billing month starts on the 5th", "owners can remove members", "refunds within 14 days", written out in several functions, or in code and in SQL |
| Permission checks | "Is this person allowed to edit?" written out in each route, some as a list of who may, others as a list of who may not |
| Names that must match | Cron strings in code and in deploy config, queue and binding names, event names, cache keys, cookie names |
| Types | A response shape declared by the server and typed again by the client. Two types with one meaning |
| Helpers | A second `formatDate`, `slugify` or `getInitials`. The same private function in several route files |
| Parallel ways | Two HTTP clients, two date libraries, two ways to show an error, with no rule for which to use |
| Markup and styles | Two modals with the same body, stylesheets that match line for line, one color table in two components |
| Words | A legal term, a price or a promise in the page, the email and the terms |

A comment that says "keep in sync with", "same as", "mirrors", "matches" or "copied from" marks one of these by itself.

## Verdict

| Verdict | When | How |
|---|---|---|
| Align now | The copies are one rule and disagree | Fix the wrong one first, then merge or compare |
| Merge | Both sides can import one file | Put the rule where both can reach it. Derive types, options and labels from it |
| Compare with a test | They can't share code: SQL, a config file, another language, a separate deploy | A test that reads both real sources and compares them |
| Leave alone | They change for different reasons, or a merge would need a flag to serve both | Nothing. Mention only a close call |

Pick the smallest step that removes the risk. A shared list is better than a new package. A test is better than a build step that generates code. Three similar lines are better than a wrong abstraction.

## Severity of a disagreement

| Level | Meaning |
|---|---|
| High | Wrong charge, access or data loss: a limit, price or permission that differs between what is shown and what is enforced |
| Medium | The app refuses what it offers, shows or prints what isn't true, or ignores input without saying so |
| Low | A label, a color or an order that differs |

## Leave alone

- Two features that look alike today and have different owners or reasons to change.
- Test data and expected values. A test should state what it expects.
- A stable public contract next to the internal model it hides, such as an API version that must not change when the database does.
- A copy that keeps two services independent on purpose, when a contract test covers it.
- Boilerplate a framework needs in each file.
- Short, obvious code: two loops, two null checks, two similar imports.

## Merging without harm

- Check what each copy does with an empty value, an unknown value and a value in a different case before you treat them as equal.
- Keep code that runs in the browser free of server-only imports and secrets. A shared file ships to both.
- A shared list that gains a value now reaches every place that reads it. Check that each one can handle the new value, such as a `switch` with no default.
- When a value is stored, changing its spelling needs a data change. Ask first.
