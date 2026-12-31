# Fallback rules

The checklist for `/slop-fallbacks`. Project rules (CLAUDE.md, AGENTS.md, Cursor rules, the KB, error-handling docs) override anything here. The examples are illustrative and mix stacks.

**The test:** when this fails at 3 AM, does anybody find out, and is everything that happens afterwards still correct? If both answers are yes, the fallback is fine.

## Kinds

| Kind | What it looks like | Usual verdict |
|---|---|---|
| Swallowed failure | An empty `catch`, `except: pass`, `catch { console.error }` on something the user asked for | Surface |
| Fake success | A callee catches and returns nothing, and the caller shows "Saved". `return { success: true }` at the end of every path. | Surface |
| Fails open | An unknown role or level gets the most generous one. A permission check that returns `true` on error. A signature check that logs and goes on | Fail closed |
| Returns its input | A convert, parse or sanitize function that returns the original value when it fails, so wrong data goes on as if it were right | Fail closed |
| Invented value | `?? 0`, `\|\| 'USD'`, `\|\| new Date()`, a default time zone, where "unknown" is a real and different answer | Surface, or make the field required |
| Empty means none | A failed read returns `[]`, and the caller treats it as "there are none": it shows an empty state, deletes, or creates a second copy | Surface |
| Old data | A branch for rows, fields or tokens from before a change. Repair or migration code that runs on every read | Delete when step 4 proves none are left |
| Old path kept | The new implementation, and the old one behind it "in case it fails" | Delete one, after checking which one runs |
| Impossible guard | A check for `null` on a value the type, the schema or the line above rules out. A catch around code that can't throw | Delete |
| Stand-in for a signal | `setTimeout(…, 300)` for an animation, a `sleep` until a server is up, a second fetch "to be sure" | Fix the cause: use the event, the promise or the callback |
| Blanket retry | Every error is retried, also a 400 or a declined card. A retry of a call that isn't safe to repeat | Fix the cause: retry only what can succeed, and make it safe to repeat |

## Verdict

- **Surface the failure:** let it reach the user, the caller or the error tracker. A log line counts only when somebody reads that log.
- **Fail closed:** refuse, return "unknown", or stop, and record it. Use this for access, money, identity and encryption.
- **Delete:** the failure can't happen, or the thing it supports is gone.
- **Fix the cause:** the fallback covers a fault in this codebase.
- **Keep:** a keep rule below applies. If the reason isn't plain from the code, the comment should give it.

## Severity

| Level | Meaning |
|---|---|
| High | Loses or corrupts data, takes or gives money wrongly, opens access, or hides a security failure |
| Medium | The user believes something worked, or sees something untrue |
| Low | A missing log line, dead handling, a flicker |

Lower it one level when the failure is rare and somebody would find out another way, such as a customer who asks. Don't lower it when nobody would ever know.

## Keep

Most quiet handlers are one of these. Don't report them one by one:

- **Browser storage and other optional features:** `localStorage` can throw in a private window. Losing a remembered tab is fine.
- **Parsing where "invalid" is an expected answer:** `JSON.parse` or a token check that returns `null`, when every caller handles `null`.
- **Side work that must not stop the main work:** analytics, a cache write, an audit log entry, a notification after an order. It should still log.
- **Clean-up:** closing a connection that may be closed already, removing a temporary file.
- **A batch that continues:** one bad item is recorded, and the rest go on.
- **Visible degradation:** the page works with less and says so.
- **A health check or probe** whose job is to turn an error into `false`.
- **Validation at the edge:** checking input from users, files, webhooks and other services. That isn't defensive code. It's the job.
- **Compatibility the project promises:** a supported API version, a documented file format, an app version that is still in the store.

## Look twice

- A handler that logs and rethrows is fine once. At every level, it fills the log with one error five times.
- A check that looks impossible can guard against data from outside the type system: a database row, an API response, a cached value. Check where the value comes from before you call it impossible.
- An error that disappears in one place can be handled one level up. Read the caller before you report it.
- A `null` that a screen shows as `0`, "Free" or "Never" is the fallback. The problem is on the screen, not in the function that returned `null`.
