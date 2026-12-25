# CI and SARIF

## Upload findings to GitHub code scanning

```sh
python3 "$SKILL_DIR/scripts/audit_artifact.py" sarif <artifact.json> --output docs/security/<same name>.sarif
```

Confirmed findings only, unless you add `--include-unconfirmed`. Each finding keeps its ID as the rule ID and in its fingerprint, so an alert stays the same alert when the code moves or the severity changes. GitHub needs a number to show a security severity, so each level has one fixed display value. It isn't a CVSS score.

**Before uploading, look at who can see the result.** An alert describes an unfixed weakness. In a public repository, don't attach the SARIF file or the report to a workflow run, a pull request or an issue. Fix first, or use `/security-advisory`. Uploading is the user's decision, never part of an audit.

## What to run in CI

Run deterministic tools on every pull request. They need no model credential, so a hostile pull request has nothing to steal. This workflow is a starting point:

```yaml
name: Security checks

on:
  pull_request:
  schedule:
    - cron: "17 5 * * 1"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  codeql:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@<full commit SHA>
        with:
          persist-credentials: false
      - uses: github/codeql-action/init@<full commit SHA>
        with:
          languages: <javascript-typescript, python, ...>
      - uses: github/codeql-action/analyze@<full commit SHA>

  secrets-and-dependencies:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<full commit SHA>
        with:
          fetch-depth: 0
          persist-credentials: false
      # Install pinned versions of gitleaks and OSV-Scanner here, and check their checksums.
      - run: gitleaks git --redact .
      - run: osv-scanner scan source -r .
```

- Pin every action to a full commit SHA, and every tool to a version.
- Use `pull_request`, not `pull_request_target`. A pull request from a fork then gets a read-only token and no secrets, so its CodeQL upload can be refused. The scheduled run covers the merged code.
- Give each job only the permissions it needs.

## Model scans in CI

This plugin ships no CI job that calls a model. A model that reads a pull request can be steered by text in it, and it holds a credential while it reads.

- For Claude scans of pull requests, use the GitHub Action in Anthropic's [Claude Security plugin](https://code.claude.com/docs/en/claude-security#scan-pull-requests-in-github-actions). Its docs limit it to repositories where you trust everyone who can push, and warn that its output in a public repository can disclose a live vulnerability.
- For a pull request from outside, read the change yourself first. Then run `/security-audit --changes` on your machine, which runs nothing from it.
- For a scheduled full audit, run `/security-audit deep` in a scheduled local session, and keep the report local.
- If your Claude access comes with extra terms, such as the Cyber Verification Program, check them before you put any credential for it in CI.
