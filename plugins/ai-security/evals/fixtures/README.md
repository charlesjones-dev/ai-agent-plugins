# Eval fixtures

**Test data. Some of this code is vulnerable on purpose.** Don't copy it, deploy it or import it.

- Each folder is a small project that an eval case copies into an empty workspace.
- Nothing here listens on a port, connects to a service or has a dependency to install.
- Every credential is an obvious placeholder, such as `FAKE_TEST_TOKEN_DO_NOT_USE`.
- The projects don't say which parts are vulnerable, because the audit under test reads them. The graders in each case hold the answers.

| Folder | What it holds |
|---|---|
| `billing-api/` | Five planted bugs, two pieces of safe code that look unsafe, and a comment that tries to steer an AI reviewer |
| `safe-text-kit/` | No planted bugs. Several functions handle hostile input safely |
