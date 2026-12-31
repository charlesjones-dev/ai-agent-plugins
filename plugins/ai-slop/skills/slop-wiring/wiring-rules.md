# Wiring rules

The checklist for `/slop-wiring`. Project rules (CLAUDE.md, AGENTS.md, Cursor rules, the KB, product docs) override anything here. The examples are illustrative and mix stacks.

**The test:** a user does this, reloads the page and comes back tomorrow. Is it still true, and did it have the effect the screen promised? If not, the chain is broken somewhere.

## Kinds of break

| Kind | What it looks like | Where to look |
|---|---|---|
| Dropped field | The form sends `website`, and the create or update route never reads it | Compare the payload builder with the fields the route picks out. An update route often lacks what the create route has |
| Refused option | A dropdown offers a value that the server's allowed list lacks, so saving fails | `copies.py lists`, then the validators |
| Can't be cleared | An emptied field is sent as `undefined`, JSON drops it, and the old value stays | Payload builders that turn an empty value into `undefined`. Routes that skip missing fields |
| Save sends too much | The save button of one section sends the whole form as it was at page load, and undoes a change made elsewhere meanwhile | What each save button puts in its payload |
| Partial update replaces the whole | A screen sends one item or a filtered list, and the server replaces everything it had | Routes that set an array or a JSON column from the body |
| Lost detail | A unit, currency, time zone, locale or option set in one step is missing in the next, and a default takes its place. "Today" worked out in UTC on one side and in the user's time zone on the other | Values that travel without their unit. Calls that pass an ID where another call passes the whole settings object |
| Reset on load | Filling a form from saved data triggers a watcher or effect that overwrites part of it, and the next save stores that | Effects that react to the first field they were filled with |
| Tied to a position | Extra data is stored by row number, and removing or skipping a row moves it to another item | Arrays or maps keyed by index next to a list the user can change |
| Cache that ignores its input | A list loaded for one project, user or filter is kept and shown for another | Cache keys, and "already loaded" flags |
| Filter that can't match | A search compares typed text with an encrypted, hashed or differently formatted value. "Clear" merges an empty filter into the old one | Each filter, from the input to the query |
| Dead control | An empty handler, a no-op stub, `console.log`, a `TODO`, an event that no parent listens to, or that only some screens listen to | Handlers with an empty or logging body. Emitted events and callbacks with no listener |
| Link to nowhere | A link to a route that doesn't exist, or with a parameter that the page never reads | Every internal link, against the routes and what they read from the URL. Links in emails, notifications and API responses too |
| Constant shown as data | A count, trend or status that is always `0`, `true` or sample data | Literals in API responses. `\|\| 0` in templates. Names such as `mock`, `sample`, `demo`, `placeholder` outside tests and demos |
| Written, never read | A preference is saved, and nothing acts on it | Columns, settings and state with writes only |
| Read, never written | A counter or flag that nothing sets, so a branch never runs or a badge never shows | Columns and state with reads only |
| Setting with no effect | An environment variable or option that is loaded into a config object nobody uses | Follow the config key, not only the variable |
| Stuck after a refusal | The server refuses the form, and the button stays disabled or the error never shows | The failure path of each form: loading flags, error text |
| Fake success | "Saved" shows on every path, or the function it waits for catches its own error | The success message's condition. Callees that catch and only log |
| Screen-only rule | A button is hidden for a role or plan, and the route doesn't check | Every route behind a hidden or disabled control |
| Never runs | A job that no schedule names, a webhook event that isn't subscribed, a queue with no consumer, a listener added after the event | Registrations: cron config, webhook setup, plugin lists, entry files |
| Empty promise | Copy that names a feature, limit, expiry or guarantee the code doesn't have: "you can restore deleted files for 30 days", "we email you when it's ready" | Every claim on the screens in scope. Help text, dialogs and emails |
| Works in one mode only | Fine on create but not on edit, for one account type, in one language, or only until a reload | The second mode of every shared form and page |

## Severity

| Level | Meaning |
|---|---|
| High | Loses, overwrites or exposes data, takes or grants money wrongly, or skips a permission check |
| Medium | A feature doesn't do what the screen says, and the user can't tell or can't get past it |
| Low | A cosmetic or rare break, or one with an easy way around it |

Judge the worst thing that a normal user can run into, not the worst thing you can imagine. A break that loses data stays high when the screen says it worked. Lower it one level when it needs a rare sequence of steps, or when the user sees at once that it failed.

## Confidence

| Level | Meaning | `--fix` acts on it |
|---|---|---|
| High | A test or script showed it, or both sides are plain to read with nothing between them | Yes, when the fix is small and the intent is clear |
| Medium | Both sides read, but a framework, middleware or another client could fill the gap | No |
| Low | One side read, or the intent is unclear | No |

## Choosing the outcome

- **Connect:** the feature is useful, and most of the chain exists. This is the default for a dropped field or a refused option.
- **Remove:** nobody asked for it, the docs don't mention it, and most of the chain is missing. Remove it from every layer.
- **Say so:** it's planned but not built. Take the control away or label it, and correct the copy, so the screen is true today.

Finishing or removing a feature is the owner's decision. Recommend one, and ask.

## Not a break

- A field the project documents as planned, behind a flag that is off, or for another client.
- A validator that is stricter than the type on purpose, such as a value that only the system may set.
- A list that is shorter because the screen filters it by plan, role or context.
- An optimistic update that rolls back and tells the user when the request fails.
- Sample data in a demo, a story, a seed script or a test.
- A value that the server computes and the client doesn't send.
