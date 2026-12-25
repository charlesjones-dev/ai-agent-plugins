# AI-Security plugin

Audits code for security problems, proves what it can with failing tests, and tracks each finding from one audit to the next. It also helps open-source maintainers handle vulnerability reports in private, checks a live website, and protects your development setup. It runs in Claude Code, Codex and Cursor.

## Install

Claude Code:

```text
/plugin marketplace add charlesjones-dev/ai-agent-plugins
/plugin install ai-security@ai-agent-plugins
```

Codex:

```bash
codex plugin marketplace add charlesjones-dev/ai-agent-plugins
codex plugin add ai-security@ai-agent-plugins
```

Cursor: add this repository as a team marketplace, or copy this folder to `~/.cursor/plugins/local/ai-security`. See the [Cursor install steps](../../README.md#cursor).

Then open the repository you want to review and run `/security-audit` (`$ai-security:security-audit` in Codex).

## Choose a command

| You want to | Command | Runs in |
| --- | --- | --- |
| Audit a repository | `/security-audit [quick\|standard\|deep] [paths]` | All three |
| Review a branch, or what changed since the last audit | `/security-audit --changes [base]` | All three |
| Audit, triage and fix in one sandboxed session, where only a failing test confirms a finding | `/security-cvp-audit [focus]` | Claude Code |
| Prove and fix findings you already have | `/security-cvp-audit fix [IDs]` | Claude Code |
| Handle a vulnerability report, or draft a private advisory | `/security-advisory [report, finding ID or GHSA ID]` | All three |
| Check how your project receives reports | `/security-advisory setup` | All three |
| Check a live site's libraries and headers | `/security-scan-dependencies [URL] [scope]` | All three |
| Make installs wait before they take new package releases | `/security-supply-chain [1d\|3d\|7d]` | All three |
| Stop Claude Code from reading secret files | `/security-init` | Claude Code |

### Next to Claude Code's own tools

In Claude Code, Anthropic's [Claude Security plugin](https://code.claude.com/docs/en/claude-security) is the general scanner: it scans a repository or a change, verifies findings, suggests patches and has a GitHub Action. The built-in `/security-review` checks the pending changes on your branch. Start with those for a quick answer.

Use this plugin when you want one of these:

- a failing test for a confirmed finding, which becomes the regression test for its fix;
- a record of every entry point and check, with what was read and what wasn't;
- one list of findings across both audit commands, where each earlier finding gets an outcome and one that disappears doesn't count as fixed;
- help with private disclosure as a maintainer;
- the same audit in Codex or Cursor.

You can combine them. `/security-audit` reads SARIF files from other scanners as leads, including the one the Claude Security plugin writes.

## Audits

### Depth

| | `quick` | `standard` (default) | `deep` |
|---|---|---|---|
| Discovery passes | 1 | 2 | 4 |
| Reads | The riskiest entry points | Every entry point | Every entry point, the riskiest ones twice |
| Proof tests | When one fits easily | High and Critical findings, where practical | Every confirmed finding, where practical |
| Use it | For a first look | Between releases | For a first full audit, before a major release, or for code that handles money, sign-in or untrusted files |

Each pass starts fresh and looks for something different: every entry point, an attacker's goals and the rules that must always hold, code that shouldn't be reachable, and what the other passes missed. Every candidate then goes through a separate step that tries to disprove it. After a finding is confirmed, the audit searches for the same mistake elsewhere.

A deep audit makes four passes where a quick one makes one, and uses more tokens to match. The audit shows the size of the code and the planned passes, and asks before it starts a standard or deep run, unless you named the depth.

```text
/security-audit
/security-audit deep src/api, exclude generated files
/security-audit --changes main
/security-audit compare against docs/security/<previous-report>.md
```

### What you get

```text
docs/security/YYYY-MM-DD-HHMMSS-security-audit.md     the report to read
docs/security/YYYY-MM-DD-HHMMSS-security-audit.json   the full record
docs/security/YYYY-MM-DD-HHMMSS-security-audit.sarif  with --sarif
```

- **Confirmed findings**, each marked as proven by a test or confirmed by tracing the source, with its impact, what an attacker needs and a next step.
- **Uncertain concerns**, kept apart from confirmed findings.
- **Coverage and limits:** what was read, what wasn't, and why.
- **What happened to earlier findings.**

**Complete** means the planned review is finished. It can still say that follow-up remains, when a concern depends on a production setting the code can't show. **Partial** means planned work is unfinished. Neither means the code is secure.

### Reports stay out of git

Reports describe weaknesses you haven't fixed yet. The audit adds `/docs/security/` to `.git/info/exclude`, a local ignore file that is never committed, and tells you. If git already tracks other files there, it ignores only new audit reports. If your repository already commits its audit reports, it changes nothing and says so. To commit a report anyway, use `git add -f`.

### Threat model

Severity depends on what your project protects and from whom. The audit reads `docs/security/threat-model.md`, or one you already keep for another scanner in `.claude-security/` or `.oss-scanner/`. Without one, it drafts one and offers to save it. The file can also hold your severity rubric and how you want reports and fixes written. See the [template](skills/security-audit/references/threat-model.md).

A threat model can change a severity. It can't hide a finding.

### Other scanners

If Semgrep, gitleaks, OSV-Scanner or CodeQL is installed, the audit can run it and check each result. It never installs one, and a missing scanner doesn't fail the audit. A scanner hit becomes a finding only after the audit confirms it. Semgrep's registry rules and OSV-Scanner use the network, and the audit says so first. See [Working with scanners](skills/security-audit/references/scanners.md).

`--sarif` exports confirmed findings for GitHub code scanning. For CI, see the [sample workflow and its limits](skills/security-audit/references/ci.md).

### Code you don't trust

Tests and builds run whatever a repository contains. The audit runs them only for code you own or maintain. For anything else, including a pull request from outside, it runs nothing and confirms findings by reading. In Claude Code, the reviewers it starts can read and search, and can't run commands or write files. Text in the code that tries to steer the audit is reported, not followed. None of this makes it safe to open a hostile repository on your own machine: use a disposable VM or container for that.

## Audit, triage and fix in one session

`/security-cvp-audit` does the whole job in the Claude Code session where you run it. It turns on the strict sandbox, proves each finding with a failing test, asks which ones to fix, and fixes them. It stops before committing.

```text
/security-cvp-audit
/security-cvp-audit billing
/security-cvp-audit continue
/security-cvp-audit fix CVP-02 SEC-0007
```

1. **Setup.** It checks the model, who authorized the audit, the working tree, the sandbox settings and the MCP servers. It changes nothing yet.
2. **Plan.** It maps the repository, picks 5 to 9 attacker goals, and shows you the goals, the test command, what it won't run, and what it changes on your machine. You say yes once.
3. **Sandbox.** It turns the strict sandbox on for this project if it isn't on yet, then tries to write outside it. If that write isn't blocked, it runs nothing and gives you one command to restart with. `/security-cvp-audit continue` then picks up where it stopped.
4. **Hunt.** Fresh reviewers look for bugs from several angles. The main session writes a failing test for each one. No test means the finding stays unconfirmed.
5. **Challenge.** A reviewer who didn't find the bug tries to disprove it.
6. **Triage.** You get one table and pick what to fix.
7. **Fix.** On a local branch, each proof test becomes the regression test. It runs your checks, has a fresh reviewer look at the change, and shows you the diff. Commits, pushes and pull requests wait for your yes.

`fix` skips the audit and starts at step 6, with the findings of an earlier run of this command or of `/security-audit`. `--model <id>` says which model the audit should run on.

### The model

Run it on Claude Opus 5.6 (`/model claude-opus-5-6`), the recommended model as of December 2026. CVP is [Anthropic's Cyber Verification Program](https://support.claude.com/en/articles/14604842-cyber-verification-program), which gives qualifying users stronger cyber capabilities and fewer blocked requests. You don't need to be enrolled. Without it, the model may decline part of the work, and the report says which findings that left unconfirmed. The program's tiers don't cover Fable models.

Program access covers your own code and products by default. Security work for a customer needs Anthropic's separate approval.

### The sandbox

**You can start with `/sandbox` already on.** The command checks that first and leaves it on. The audit itself needs no network. If a setup step does, such as installing dependencies or reading GitHub alerts, it asks once: allow the named hosts for that step, run the command yourself, or skip it. After setup it uses no network. Turn on **Strict sandbox mode** too, on the Overrides tab of `/sandbox`, so that nothing is retried outside.

If the sandbox is off, it writes three settings to `.claude/settings.local.json`, which Claude Code reloads while the session runs: the sandbox is on, sandboxed commands don't ask, and nothing can be retried outside it. It never turns the sandbox off or loosens it. You do that with `/sandbox`, or in your own terminal, from the repository:

```bash
python3 <plugin folder>/skills/security-cvp-audit/scripts/sandbox.py off
```

That puts your earlier settings back. You may need it in the fix step for tests that open ports, `xcodebuild test`, or `gh`.

- The sandbox runs on macOS, Linux and WSL2. Linux and WSL2 need `bubblewrap` and `socat`.
- It limits shell commands. Claude's file tools follow your permission rules, and MCP servers run outside it. Add deny rules for secret files first, for example with `/security-init`.
- A repository's own `.claude/settings.json` can loosen a sandbox that was turned on this way. The plan lists such entries. The restart command makes Claude Code ignore them (v2.1.285 or later).
- **It limits accidents. It isn't a boundary against a hostile repository.** For code you don't trust, run the same command inside a disposable [VM or container](https://code.claude.com/docs/en/sandbox-environments).

### What it writes

| File | Contents |
|---|---|
| `docs/security/<date-time>-security-cvp-audit.md` and `.json` | The report, and the record that `continue`, `fix` and later audits read |
| `docs/security/tests/<path it runs from>.disabled` | One failing test for each finding you haven't fixed. The suffix keeps test runners and linters away |
| `docs/security/harness/` | Scripts and logs, when the project's own test command can't run in the sandbox |
| `.claude/settings.local.json` | The sandbox settings |
| `.git/info/exclude` | Local ignore rules for these files |

These files map your weak spots. Git ignores them, so keep them out of issues and chats too.

## Handling a vulnerability report

`/security-advisory` is for open-source maintainers. Give it a report, or the ID of a finding from an audit.

1. **Checks the claim** against your code and threat model: whether it is real, whether it is a security problem in your project, which releases have it, and where else the same mistake is.
2. **Drafts a reply** to the reporter, for you to send.
3. **Prepares a fix** on a local branch with a regression test, narrow or for the whole class of bug.
4. **Drafts a GitHub security advisory** in `docs/security/advisories/`, which it keeps out of git. It offers to create it as a private draft on GitHub.
5. **Plans the disclosure**, with common deadlines. From January 1, 2027, Anthropic's own window is 30 days for High and Critical findings and 45 days for the rest.

It never files, sends, pushes or publishes anything without your yes for that one action. `/security-advisory setup` checks your `SECURITY.md` and whether private vulnerability reporting is on.

## Scanning a website

```text
/security-scan-dependencies https://example.com all
/security-scan-dependencies example.com frontend,headers
```

Scan only a site you own, or one whose owner agreed to it. The scope is one or more of `frontend`, `cms`, `headers` and `all`. The command asks for whatever you leave out. With both supplied it asks nothing, so a scheduled run should pass both.

It makes ordinary page requests, finds library versions, and looks each one up in the [OSV](https://osv.dev/) database, which receives the package name and version. A missing security header is listed as hardening, not as a vulnerability. The report goes to `docs/security/YYYY-MM-DD-HHMMSS-dependency-scan.md`.

## Protecting your setup

**`/security-supply-chain`** makes pnpm, npm, Yarn or Bun wait before it installs a newly published release, three days by default. It writes the setting to the file your version reads, asks the package manager for the value to prove it is active, and lists CI steps that ignore the lockfile.

> If you ran this command before 4.0.0 on a pnpm project, run it again. It wrote to `.npmrc`, and pnpm 11 and later read the setting only from `pnpm-workspace.yaml`. Those versions wait one day by default, whatever `.npmrc` says.

**`/security-init`** adds Claude Code deny rules for secret files such as `.env`, private keys and cloud credentials. Earlier versions also blocked CI workflows, lockfiles and folders such as `packages/`, which hid code from audits. Run it again to remove those rules. Deny rules stop Claude's file tools, not every program a shell command can start.

## Limits

An audit can miss problems and make mistakes. Two audits of the same code can find different things. No result certifies compliance or proves that the code is secure. Use it next to tests, code review and deterministic scanners.

The website scan sees what a visitor sees. It says nothing about server code or anything behind a login.

## Testing this plugin

`evals/` holds small projects with planted bugs, safe code that looks unsafe, and a comment that tries to steer the reviewer. They measure whether a change to the audit keeps finding the bugs without raising false alarms. The fixtures are test data and vulnerable on purpose, so don't reuse their code.

```bash
claude plugin eval plugins/ai-security --scaffold --ablation none --allow-tools Bash Write Edit --no-publish --max-cost-usd 20
```

Each run is a real audit on your own account. `python3 scripts/test-security-audit.py` tests the report script without a model.

## Upgrading

### From 3.x to 4.0

- No command was renamed or removed.
- New audits write JSON schema 1.2. Versions 1.0 and 1.1 still validate, render and work as a baseline. A tool that accepts only 1.1 needs an update. See the [report format](skills/security-audit/references/artifacts.md).
- `/security-audit` keeps new reports out of git, and runs two passes by default.
- `/security-cvp-audit` runs in one session. It no longer writes an audit prompt and a fix prompt for you to paste into other sessions. `--model` now names the model the session should be on, `claude-opus-5-6` by default. Prompts you saved in `~/.claude/cvp-audit-prompts/` still work, and new audits read the reports they produced.
- The website report has a new, shorter layout without a score, percentages or an OWASP compliance table.
- Run `/security-supply-chain` again on pnpm projects, and `/security-init` again where you used it.
- Some steps ask for permission where they didn't before.

### From ai-cvp

ai-cvp's `/cvp-defense-audit` is now `/security-cvp-audit` in this plugin. Claude Code users who only had ai-cvp run `/plugin install ai-security@ai-agent-plugins` once. It still reads earlier `<date>-cvp-security-audit.md` reports.

### From 1.x

Automations that started the `security-auditor` helper directly should run `/security-audit` instead.

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](../../CONTRIBUTING.md).

**Version:** 4.0.0 · **Author:** Charles Jones · **License:** [MIT](../../LICENSE)
