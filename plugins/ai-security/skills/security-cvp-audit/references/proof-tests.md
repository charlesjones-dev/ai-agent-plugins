# Proof tests

How `/security-cvp-audit` proves a finding, where the files go, and what to do when the sandbox gets in the way.

## Write one

- Follow the repository's test framework, naming and mocking. Copy the setup of an existing test. Add no dependencies.
- Put `cvp` in the file name, so proofs are easy to find: `*.cvp.test.ts`, `test_cvp_*.py`, `*_cvp_test.go`, `CVP*Tests.swift`.
- State the rule that should hold, so the test fails now and passes once the bug is fixed.
- Keep the disputed control real. A test that mocks the missing check proves nothing. Mock only outside services, and libraries that call the network while they verify something, such as key set fetches, certificate checks, license checks and telemetry.
- Use the smallest test that shows the broken rule. Don't chain bugs into a full exploit or write reusable attack code.
- With no test framework, use the language's own runner (`node --test`, `python -m unittest`, `go test`, `cargo test`, `swift test`).

A finding is **Confirmed** only when its test fails for the reason you claim. A missing mock, a blocked network call or a setup error isn't proof. Check that the run counted the test: a run that executes no tests also "passes". Everything else is Unconfirmed, with the missing evidence named.

## Where files go

A failing test in the source tree breaks the build, so it sits there only while it runs:

1. Write the test at `docs/security/tests/<path it runs from>.disabled`, such as `docs/security/tests/src/auth/session.cvp.test.ts.disabled`. Store helpers and fixtures the same way.
2. Copy it to its source path without `.disabled`, run it, and delete the copy.
3. In the fix stage, move it to its source path for good. It becomes the regression test.

Keep other files you need, such as scripts and logs, in `docs/security/harness/`, with no extension that the repository's compiler, test runner or linter picks up. Build in a `mktemp -d` folder outside the repository, and delete it afterward.

## When the sandbox blocks the test

- **Tests that open ports or start servers** can fail. Call the handler in the same process instead.
- **A missing dependency** can't be installed in the sandbox. Note it, and go on with findings that don't need it.
- **The test command itself fails:** another harness, such as calling the compiler and test runner directly, beats no proof. Its result counts only if the same test would also compile and run unchanged in the real project. Record both commands, and run the real one in the fix stage.

## Apple apps

`swift test` on a SwiftPM package works in the sandbox. `xcodebuild test` doesn't, because the simulator is out of reach. `xcodegen` and `xcodebuild` builds fail too, because Foundation writes to the per-user temporary folder, which the sandbox blocks.

- Prefer a SwiftPM target if the code under test has one.
- Otherwise compile the test and the code it needs with `swiftc`, and run it with `xcrun xctest`.
- Record the `xcodebuild test` command for the real project. The fix stage runs it, once the user has turned the sandbox off.
- If the project file lists its sources one by one, run `xcodegen generate` or add the test to its target when a test enters the source tree, and undo that when it leaves.
