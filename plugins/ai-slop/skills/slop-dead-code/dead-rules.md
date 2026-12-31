# Dead code rules

The checklist for `/slop-dead-code`. Project rules (CLAUDE.md, AGENTS.md, Cursor rules, the KB, CONTRIBUTING.md) override anything here. The examples are illustrative and mix stacks.

**The test:** if this were gone, would any user, job, build, test of live behavior or outside client notice? If you can't name one after looking, it goes.

**The exception:** a caller you can't see from the repository. Ask about it. Don't assume either way.

## What to look for

| Kind | What it looks like |
|---|---|
| Unused file or component | Nothing imports, links or renders it |
| Unused function or method | Defined and exported, never called. Often a wrapper class or API client that covers every endpoint |
| Unused option | A prop, parameter or flag that no caller passes, with the branch it switches |
| Unused setting | An environment variable or config key that nothing reads, or that loads into an object nobody uses |
| Unused styles | Classes no markup uses, rules for a decoration that is gone |
| Unused package | In the manifest, imported nowhere |
| Old copy | `CardV2` next to `Card`, `utils-old.ts`, `*.examples.js`, `*.backup`, two versions of one helper |
| Finished one-time work | An import tool for a system that is gone, a backfill that ran, a codemod, a setup script for an old host |
| Settled branch | `if (FLAG)` where the flag is always on, a check for a version the project no longer supports |
| Dead route | An endpoint that no client in the repository calls, a page that only a typed URL reaches |
| Dead chain | Code that only other dead code uses |
| Dead test support | Fixtures, mocks and helpers no test loads, a setup file the runner never reads |
| Leftover docs | Setup steps, settings and architecture notes for something that no longer exists |

## Hidden callers

Check every one that fits the stack before you call something dead:

- **Framework conventions:** file-based routes, layouts, middleware, plugins, lifecycle methods, hooks named by convention, `getServerSideProps`-style exports, Django management commands and template tags, Rails concerns, Spring and .NET handlers.
- **Auto-imports:** Nuxt, `unplugin-auto-import`, Rails, Laravel. The name in a template can carry a folder prefix, such as `UserAvatar` for `user/Avatar.vue`, or a kebab-case spelling.
- **Strings:** dynamic imports, `resolveComponent`, `getattr`, `Class.forName`, `NSClassFromString`, `require(path)`, a registry keyed by name, an event name, a translation key, a CSS class built from parts (`` `badge-${color}` ``).
- **Decorators and annotations:** `@app.route`, `@pytest.fixture`, `@EventListener`, `@objc`, `@Test`, `#[tauri::command]`.
- **Config:** package scripts, CI workflows, Docker files, cron and worker config, bundler entries, `tsconfig` paths, storyboards, manifests.
- **Interfaces:** a method that an interface, protocol, abstract class or library callback requires, such as a storage adapter you pass to a library.
- **Package pins:** a dependency listed only to fix the version of another package. The lockfile, an `overrides` block or a doc says so.
- **Serialization:** fields that only JSON, an ORM or a template reads.
- **Side effects:** a module imported only to run it, such as a polyfill or a registration.
- **Outside the repository:** a published package, a public API, a mobile app, another service, a script on a server, a link in an email that was already sent.

A mention isn't a use. An export list, a re-export, a type that nobody imports, a comment, a doc or the thing's own test doesn't keep it alive.

## Confidence

| Level | Meaning | `--fix` acts on it |
|---|---|---|
| High | Private to the repository, and no hidden caller fits: no convention, string, interface or other client could reach it | Yes, except "never connected" |
| Medium | No caller found, but the stack has conventions or strings that could reach it, or it's a route that a client outside the repository might call | No |
| Low | Exported from a published package, part of a public API, or reachable from outside | No |

Leads from CSS are medium at most when the code builds class names from parts, or when a library or a CMS writes the markup.

## One-time scripts

Deleting a script is safe when its job is done, and a mistake when it isn't. Look for proof that it ran: a migration log, a tracker, a dated note, the code that needed it going away. Without proof, ask. Never run the script to find out.

## Keep

- Public exports of a published package, and routes a documented API lists.
- Code behind a flag that is off because a launch is planned.
- Applied database migrations. They're the record of how the schema got here.
- Code a license, a contract or a regulation requires.
- A test helper that live tests use.
- A stub or default method that a library requires.
