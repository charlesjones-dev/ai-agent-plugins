# AI-Compliance plugin

Audits the licenses of your open-source dependencies, flags copyleft and missing-license risks, and generates NOTICE or ATTRIBUTION files. It also checks an app's code for the legal risks that often catch small apps at launch.

Open-source licenses carry legal obligations. A GPL-licensed dependency in a proprietary project can require you to disclose your source code. AGPL can do the same for a SaaS application, because network use triggers its copyleft. A dependency with no license is legally "all rights reserved", and you can't use it without explicit permission. This plugin scans your dependency tree, identifies licenses and flags conflicts with your project's license. It also generates a file with the copyright and license notices that licenses such as MIT, BSD and Apache 2.0 require you to keep.

## Installation

Claude Code:

```
/plugin marketplace add charlesjones-dev/ai-agent-plugins
/plugin install ai-compliance@ai-agent-plugins
```

Codex:

```
codex plugin marketplace add charlesjones-dev/ai-agent-plugins
codex plugin add ai-compliance@ai-agent-plugins
```

Cursor: add this repository as a team marketplace, or copy this folder to `~/.cursor/plugins/local/ai-compliance`. See the [Cursor install steps](../../README.md#cursor).

## Skills

### `/compliance-license-audit`

Audits the open-source licenses in your dependency tree, and asks a few questions first.

#### What it checks
- Detects your project's license and asks you to confirm it
- Scans dependency manifests (package.json, requirements.txt, .csproj, go.mod, Cargo.toml, etc.)
- Identifies the licenses of direct and transitive dependencies
- Scans source code for license headers and vendored or copied code
- Classifies licenses as Permissive, Weak Copyleft, Strong Copyleft, Non-Open-Source / Restrictive, or Unknown / No License
- Flags conflicts with your project's license
- Identifies dependencies with no license (highest legal risk)
- Gives a License Compliance Score (0-100)
- Lists unmet license obligations (missing NOTICE files, attribution, etc.)
- Suggests alternatives for problem dependencies

#### Usage
```
/compliance-license-audit
```

The skill asks about:
1. Your project's license (auto-detected with confirmation)
2. Audit scope (full, dependencies only, or source code only)
3. Risk tolerance (strict, moderate, permissive only, or informational)
4. Whether to include transitive dependencies

It saves the report to `docs/compliance/YYYY-MM-DD-HHMMSS-license-audit.md`.

### `/compliance-notice-generate`

Generates NOTICE, ATTRIBUTION, or THIRD-PARTY-NOTICES files from your dependency tree.

#### What it does
- Writes one of four formats: NOTICE, THIRD-PARTY-NOTICES.md, ATTRIBUTION.md, licenses.json
- Covers production dependencies only, all of them, or custom dependency groups
- Includes the full license text wherever the license requires it, or for every dependency
- Copies the `NOTICE` contents of Apache-2.0 dependencies
- Extracts copyright notices from LICENSE files
- Handles dual-licensed packages
- Reads the package ecosystems listed below
- Finds existing attribution files and asks how to handle them

#### Usage
```
/compliance-notice-generate
```

The skill asks about:
1. Output format (NOTICE, THIRD-PARTY-NOTICES.md, ATTRIBUTION.md, or licenses.json)
2. Content scope (production only, all, or custom)
3. Which full license texts to include (where the license requires it, or for every dependency)
4. How to handle existing attribution files (if any)

It saves the file to the project root.

### `/compliance-legal-audit`

Audits an app's code for legal risks that break nothing when they're wrong. No test fails and no log shows an error, so they're easy to ship. It's written for solo founders and small teams who build a SaaS with AI coding agents and launch without a lawyer. It changes no source files until you pick the fixes.

#### What it checks

It always runs the launch checks. It loads each other module only when the code shows the feature, so a typical run reads a few files, not all of them.

| Module | Loads when the code has | What it looks for |
|--------|-------------------------|-------------------|
| Launch | always | Marketing claims and social proof the code contradicts or that are placeholders, legal pages that are missing or still a template, the seller's name and address, terms acceptance and its stored record, personal data sent to logs, analytics, error trackers and AI prompts, personal data that is public by default, and referrals to `/accessibility-audit` and a security review |
| Privacy | accounts or stored personal data, cookies or a consent banner, third-party scripts, fonts or embeds, child or health signals | Children's data (COPPA), Google Fonts and other CDNs (GDPR), session replay (CIPA), cookie consent and Global Privacy Control, pixels and video (VPPA), account deletion that reaches every copy and stops billing, health, biometric and recording data, and consent withdrawal |
| Commerce | a charge path, or team plans and business customers' data (then only the DPA check) | Renewal terms, consent records, reminders and online cancellation (California's auto-renewal law), hidden fees and fake urgency, EU withdrawal rights and the order button, card data on the server and the processor's restricted list, tax settings, and a DPA and subprocessor list for business customers |
| Messaging | email, SMS or calls | Unsubscribe link and postal address (CAN-SPAM), consent before the first email outside the US, mailbox-provider rules, and marketing texts and AI voice calls (TCPA) |
| User content | uploads, posts or chat | DMCA setup, intimate-image removal within 48 hours (Take It Down Act), a way to report and preserve child abuse material, and EU Digital Services Act basics |
| AI | a model SDK or API | AI disclosure and output marking (EU AI Act, California), companion chatbot laws, and AI provider terms and data settings against the privacy policy |
| Platforms | an iOS or Android app, a desktop app in a store, a backend or website that shares accounts with a store app, extra Google OAuth scopes, a runtime scraper or a product built on another platform's API | App Store and Google Play review rules, app store age signals (California's AB 1043 from January 1, 2027, plus Texas, Alabama, Utah and Louisiana), Google OAuth verification for restricted scopes, and third-party API terms |

It also flags regulated activities, such as moving money for others, betting, telehealth or decisions about jobs and credit, for a specialist, and goes on with the rest of the audit.

#### How it reports

- It checks that the checkout matches the deployed branch, and audits the remote branch if the checkout is behind.
- It asks at most four questions, after it has read the code: where you sell, who your users are, who the seller of record is, and whether you handle sensitive data. Each has a default if you skip it.
- It keeps three questions apart for each item: does the feature exist, does the law apply, and is the control in place. A public site or an SDK import never decides that a law applies.
- Each item gets a status (FOUND, PARTIAL, NOT FOUND, N/A, CAN'T VERIFY FROM CODE or REFERRED), `file:line` evidence, a confidence level, who enforces it (a platform, private plaintiffs or a regulator) and a fix.
- The report sorts problems by urgency, lists the modules it loaded and skipped, lists rules that start soon, and ends with a checklist of what only you can check outside the repo, grouped by milestone: before launch, before the first payment, before marketing email, before user uploads, before a store launch and before the first business customer.
- Each law fact points to a dated record in `references/sources.md`, with its status and primary source. The audit re-checks a fact when it is old, pending, stayed or upcoming, or known only from secondary sources. Penalty figures say whether they are a maximum, a fixed amount or a minimum.

This is an engineering review, not legal advice. Have a lawyer review anything that depends on who your users are or where you sell.

#### Usage

```
/compliance-legal-audit
/compliance-legal-audit only email and checkout
/compliance-legal-audit skip ai
/compliance-legal-audit https://example.com
```

It saves the report to `docs/compliance/YYYY-MM-DD-HHMMSS-legal-audit.md` and ends with numbered questions. Answer them, and it makes the fixes you picked. Claude Code, Codex and Cursor also start it when you ask for a legal or compliance audit of your app.

## License classifications

| Classification | Examples | Risk Level |
|---------------|----------|------------|
| Permissive | MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, Unlicense | Low |
| Weak Copyleft | LGPL-2.1, LGPL-3.0, MPL-2.0, EPL-2.0 | Moderate |
| Strong Copyleft | GPL-2.0, GPL-3.0, AGPL-3.0, SSPL-1.0 | High-Critical |
| Non-Open-Source / Restrictive | BUSL-1.1, Elastic-2.0, Commons Clause | Critical |
| Unknown / No License | Unidentified license, or all rights reserved by default | Critical |

## Supported package ecosystems

| Ecosystem | Manifest | Lock File |
|-----------|----------|-----------|
| Node.js | package.json | package-lock.json, yarn.lock, pnpm-lock.yaml |
| Python | requirements.txt, pyproject.toml, Pipfile | Pipfile.lock, poetry.lock |
| .NET | *.csproj, packages.config | packages.lock.json |
| Go | go.mod | go.sum |
| Rust | Cargo.toml | Cargo.lock |
| Ruby | Gemfile | Gemfile.lock |
| PHP | composer.json | composer.lock |
| Java/Kotlin | pom.xml, build.gradle | - |

## What the common licenses require

- MIT: "The above copyright notice and this permission notice shall be included in all copies"
- Apache 2.0: give recipients a copy of the license, and reproduce the NOTICE file if the project ships one
- BSD 3-Clause: "Redistributions in binary form must reproduce the above copyright notice", with the conditions and the disclaimer

## Recommended workflow

1. Run `/compliance-license-audit` to see which licenses your dependencies use
2. Fix the critical findings (conflicting or missing licenses)
3. Run `/compliance-notice-generate` to create the attribution files your licenses require
4. Add the attribution file to your release checklist
5. Before launch, and after you add signup, payments, email, uploads, AI features, a mobile app or a new tracker, run `/compliance-legal-audit`

## Plugin details

| Field | Value |
|-------|-------|
| Version | 1.4.0 |
| Author | [Charles Jones](https://charlesjones.dev) |
| License | MIT |
| Repository | [ai-agent-plugins](https://github.com/charlesjones-dev/ai-agent-plugins) |

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](../../CONTRIBUTING.md).
