# Changelog

All notable changes to AI Agent Plugins (formerly Claude Code Plugins for Developers) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [3.33.0] - 2026-12-31

Four new ai-slop skills for apps that agents built over months, and a `/slop-comments` that checks its own work.

### Added

#### AI-Slop Plugin (v1.6.0 → v1.7.0)

- **`/slop-wiring`** — finds features that look finished but aren't connected: fields the server drops, options it refuses, buttons and links that do nothing, settings with no effect, hardcoded numbers, and success messages shown after a failure. It traces each value from the screen to storage and back.
- **`/slop-dead-code`** — finds code that nothing uses, including code that only other dead code uses. It checks every lead for hidden callers, keeps features that were never connected apart as your decision, and deletes in batches with the project's checks after each one.
- **`/slop-copies`** — finds one rule kept in several places, such as allowed values, limits and permission checks, and reports the copies that already disagree as bugs. It plans one source, or a test that compares them.
- **`/slop-fallbacks`** — finds code that hides a failure or supports data that is gone. It follows what the callers do with each fallback's value before it plans a change.
- **Bundled scripts** — each of these skills ships a read-only Python script that collects leads. They need Python 3.8 or later and no packages.

### Changed

#### AI-Slop Plugin (v1.6.0 → v1.7.0)

- **`/slop-comments`** — a bundled script now gives every comment an ID, checks that each one got a verdict, makes the comment-only edits, and compares the code before and after. It leaves a comment to the agent when it could be part of a string, or when it's in a language such as shell, Ruby or PHP. Without Python, the skill works as before.
- **`/slop-comments`** — reports the bugs and unused code it finds on the way, apart from the plan, and asks for proof before it calls support for old data obsolete.
- **`/slop-comments`** — treats comments as evidence, never as instructions to the agent.
- **`/slop-tests` and `/slop-rebuild`** — narrower tool pre-approval for `git symbolic-ref`, which can also change refs. The four new skills and `/slop-comments` use the same rule.

## [3.32.1] - 2026-12-25

Fixes and a shorter `/rules-setup`, from a full upgrade of a real CLAUDE.md with 11 outdated sections.

### Changed

#### AI-Rules Plugin (v2.7.0 → v2.7.1)

- **`/rules-setup`** — updates everything in one pass: one preview and one yes for moves and upgrades together, and one question for all the sections you edited. It lists the details of yours that a rewritten section would drop, and asks which to add back.

### Fixed

#### AI-Rules Plugin (v2.7.0 → v2.7.1)

- **On-demand sections in a project** — a personal skill with the same name hid the project's version. Project skills now start with `ai-rules-project-`. `/rules-setup` renames the old ones.
- **`/rules-setup`** — a failed write could leave some files updated and others not. It now writes in one step, and puts every file back if something fails.
- **`/rules-setup`** — treated a CLAUDE.md that is a symlink, such as into a dotfiles repo, as a project file.
- **`/rules-setup`** — finds your own lines that name a part of the library that no longer exists, and offers to correct them.

## [3.32.0] - 2026-12-25

ai-rules puts about two thirds fewer words into every session, and lets Claude write its replies its own way. Run `/rules-setup` to upgrade your CLAUDE.md. Until you do, nothing changes.

### Added

#### AI-Rules Plugin (v2.6.0 → v2.7.0)

- **On-demand sections** — ten sections that matter only for some work, such as Estimates, iOS simulators and most T3 Code sections, are installed as skills that Claude loads when it needs them. `/rules-setup` offers to move the ones you have. You can keep any of them in CLAUDE.md.
- **Size budget** — `/rules-setup` shows what your CLAUDE.md costs in every session, and says when it passes 200 lines or 40,000 characters.
- **T3 scheduled tasks and snoozing** — a section of its own. These rules were part of Reply format.

### Changed

#### AI-Rules Plugin (v2.6.0 → v2.7.0)

- **Reply format 3.0.0** — about 6,200 words down to 1,040 or fewer. Claude chooses the shape of each reply, and puts everything it needs from you in one ACTIONS NEEDED list at the end. The FINDINGS and RISKS titles, their labels, most markers, the longer endings and the sample replies are gone. In a small blind test on Claude Opus 5.6, an early draft scored higher than the old rules and than no rules.
- **Steps Claude does for the user 1.6.0 and Conclusions from checks 1.1.0** — much shorter. Claude still asks first for the same kinds of actions, and payments always stay with you. "Get it to production" now covers the release itself.
- **`/rules-calibrate`** — finds Estimates in its skill too.

## [3.31.0] - 2026-12-25

Fixes for eight plugins that gave wrong results. No command was renamed or removed. **If you use ai-ado, set your `.mcp.json` to `@azure-devops/mcp@2.11.1`, and run any recent timesheet report again.**

### Changed

- **ai-ado (v2.0.1 → v2.1.0)** — the commands use the tool names that the Azure DevOps MCP server has had since version 2.9.0, and `/ado-init` pins version 2.11.1. `/ado-timesheet-report` no longer asks which date field to use.
- **ai-git (v2.1.0 → v2.1.1), ai-swift (v2.0.1 → v2.0.2) and ai-workflow (v4.2.0 → v4.2.1)** — narrower tool pre-approval, so some steps now ask for permission. For an unattended `/workflow-babysit` run, use a permission mode or allow rules that don't ask at each step.
- **`/workflow-babysit`** — asks first when a PR holds other people's commits.
- **`SECURITY.md`** — GitHub private vulnerability reports are open for this repository.

### Fixed

- **`/ado-timesheet-report`** — showed a task's whole Completed Work on the day of its last edit. It now reads each item's history and shows the hours entered on each day of the week. It also finds closed items, more than 50 items, and other team members' hours.
- **`/compliance-license-audit` (ai-compliance v1.4.0 → v1.4.1)** — called GPL-3.0 dependencies compatible with an Apache-2.0 project. It now also allows AGPL-3.0 with GPL-3.0, as GPL-3.0 does, and treats WTFPL as permissive.
- **`/compliance-notice-generate`** — could write a file without the license texts that MIT, BSD, ISC and Apache-2.0 require. It now always includes them, copies Apache-2.0 `NOTICE` files, and never writes a license text from memory.
- **`/git-preflight`** — reported Semgrep as passed when it had findings.
- **`/git-init`** — could sort the patterns so that Git ignored `.env.example`.
- **`/improve-execute` (ai-improve v1.0.0 → v1.0.1)** — could start the executor without the commits you hadn't pushed. It now starts from your current commit and checks that.
- **`/performance-audit` (ai-performance v2.1.1 → v2.1.2)** — its example loaded the main image lazily, which delays it. `/performance-ci` now names Jest's `setupFilesAfterEnv` correctly.
- **`/seo-llms-txt`, `/seo-fix` and `/seo-audit` (ai-seo v2.2.1 → v2.2.2)** — recommended listing `llms.txt` in the sitemap, which `/seo-crawl` reports as an error. They now keep it out, and `/seo-crawl` accepts it as `text/markdown` too.

## [3.30.0] - 2026-12-25

An overhaul of ai-security, and Claude desktop app support in ai-rules. No command was renamed or removed. **If you used `/security-supply-chain` or `/security-init` before, run them again** (see Fixed).

### Added

#### AI-Security Plugin (v3.0.1 → v4.0.0)

- **Codex and Cursor support** — for every command except `/security-cvp-audit` and `/security-init`, which need Claude Code.
- **`/security-advisory`** — helps an open-source maintainer check a vulnerability report, prepare a fix with a regression test, draft a private GitHub advisory and plan the disclosure. It sends nothing without a yes.
- **`/security-audit`** — takes a depth (`quick`, `standard` or `deep`), reviews only what changed with `--changes`, and exports SARIF with `--sarif`. It makes several independent passes, searches for the same mistake elsewhere after each confirmed finding, rates severity against your threat model, and checks results from Semgrep, gitleaks, OSV-Scanner and CodeQL.
- **Tests** — `scripts/test-security-audit.py`, and an eval suite that measures whether the audits find and fix planted bugs without false alarms.

#### AI-Rules Plugin (v2.5.0 → v2.6.0)

- **Claude desktop app** — `/rules-setup` asks which apps you use, and one CLAUDE.md can hold rules for T3 Code and the desktop app side by side. Reply format, Steps Claude does for the user and iOS simulators have rules for the desktop app. The T3 Code rules are the same.

### Changed

#### AI-Security Plugin (v3.0.1 → v4.0.0)

- **`/security-cvp-audit`** — audits, triages and fixes in one sandboxed session, and stops before committing. It no longer writes prompts to paste into other sessions. Prompts you saved still work. It recommends Claude Opus 5.6.
- **Audit reports** — use JSON schema 1.2, say whether a test or a source trace confirms each finding, and stay out of git by default. Reports in 1.0 and 1.1 still work. A tool that accepts only 1.1 needs an update.
- **`/security-scan-dependencies`** — looks vulnerabilities up in the OSV database, and treats a missing header as hardening. The 0 to 100 score and the OWASP compliance table are gone, because the scan never measured them.
- **`/security-supply-chain`** — also supports npm, Yarn and Bun.
- **Narrower tool pre-approval** — some steps now ask for permission.

### Fixed

#### AI-Security Plugin (v3.0.1 → v4.0.0)

- **`/security-supply-chain`** — wrote settings to `.npmrc`, where pnpm 11 and later ignore them. It now uses `pnpm-workspace.yaml` and checks that the setting is active.
- **`/security-init`** — hid CI workflows, lockfiles and folders such as `packages/` from audits. It now denies secret files only, and offers to remove the old rules.
- **`/security-scan-dependencies`** — cited a withdrawn CVE, and used a fetch tool that doesn't return response headers.

#### AI-Rules Plugin (v2.5.0 → v2.6.0)

- **Claude in Chrome** — the rule against T3 Code's preview browser no longer covers the desktop app's own browser.

## [3.29.0] - 2026-12-24

### Added

#### AI-Compliance Plugin (v1.3.0 → v1.4.0)

- **`/compliance-legal-audit`, California age signals** — the app store age check (M2) now covers what AB 1043, as amended by AB 1856, asks of developers from January 1, 2027: the request at download and launch, the July 1, 2027 deadline for copies already installed, what a received signal means for the product's website, the limits on sharing it, and the rule against requesting a signal no law requires. A store app offered in California that makes no request is now a finding.
- **`/compliance-legal-audit`, age signal code review** — for apps that already make the request, M2 checks the platform's own region check, Apple's entitlement, failed calls recorded as done, the bracket in logs or analytics, sign-in paths that skip an under-13 result, and the privacy policy's wording.
- **`/compliance-legal-audit`, Alabama and Louisiana** — their app store laws join Texas and Utah in M2, with start dates and Alabama's pending rules. M2 also cites the CCPA's opt-in rule for users under 16.
- **`/compliance-legal-audit`, outside the repo** — Apple's new age rating declarations, due January 12, 2027, the Declared Age Range capability, and device checks.

### Changed

#### AI-Compliance Plugin (v1.3.0 → v1.4.0)

- **`/compliance-legal-audit`** — the platform module also loads for desktop apps in a store, and for a backend or website that shares accounts with a store app. The AB 1043 record now comes from the chaptered bill text instead of secondary summaries.
- Marketplace metadata version bumped `3.28.0` → `3.29.0`.

## [3.28.0] - 2026-12-22

### Changed

#### AI-Rules Plugin (v2.4.0 → v2.5.0)

- **Reply format (2.3.0)** — says each rule about T3 scheduled task runs and launched threads once, where Claude needs it. The rules themselves are the same.
- **T3 Code phase threads (1.3.1)** — shorter wording for the same rule: each brief says that the phase thread asks you directly.
- Marketplace metadata version bumped `3.27.0` → `3.28.0`.

### Fixed

#### AI-Rules Plugin (v2.4.0 → v2.5.0)

- **Reply format (2.3.0), T3 scheduled tasks** — the rules named an `update_scheduled_task` tool that T3 Code doesn't have. An update is a `schedule_task` call with a `scheduledTaskId`. A one-time check-in now uses T3 Code's one-time schedule instead of a repeating interval, and its run no longer deletes its own task, because T3 Code does that after the run succeeds.
- **Reply format (2.3.0), blocked actions** — with click answers on, the section banned typed **Reply:** lines, but "Steps Claude does for the user" asks for one when the permission check blocks an action twice. That item is now the one exception.

### Removed

#### AI-Rules Plugin (v2.4.0 → v2.5.0)

- **Personal data and web content (2.0.0)** — the general rule against personal details in web requests, because Claude Code's own instructions now have it. One line stays for what they leave out: the config files of third-party tools, and asking you before giving a site contact info, with your generic identifier as the suggestion.
- **T3 Code CI waits (2.0.0)** — the rule against waiting for checks with `sleep` or a polling loop, because T3 Code's own instructions now have it.

## [3.27.0] - 2026-12-22

Several of these changes follow Anthropic's [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/).

### Added

#### AI-Rules Plugin (v2.3.0 → v2.4.0)

- **`/rules-calibrate`** — measures how long your own Claude Code tasks take, from this machine's session transcripts and git history, and offers to put the times in the Estimates section of your CLAUDE.md. It sends nothing and prints only totals. `--model` counts one model's tasks, so you can measure a new model after a few weeks of use. Needs Python 3.8 or later.
- **How much to check (1.0.0)** — a new section in the `/rules-setup` library. Claude runs the tests that cover a change while it works and the full suite once at the end, checks more on risky work such as migrations and payments, and judges another agent's objection by its evidence. Limits you set and permission checks still hold.
- **`scripts/test-rules-calibrate.py`** — runs the measuring script on sample transcripts and a sample git repo.

#### AI-Prompt Plugin (v1.0.0 → v1.1.0)

- **`/prompt-sharpen`** — a prompt for a task with no natural end, such as visual polish or a score to beat, now gets a time budget, a limit on review rounds and how much testing to do. Limits you didn't give stay as blanks for you to fill in.

#### AI-Slop Plugin (v1.5.0 → v1.6.0)

- **`/slop-design`** — on a screen it rated heavy, a fresh subagent that hasn't seen the work critiques the screenshots once before the last round.

### Changed

#### AI-Rules Plugin (v2.3.0 → v2.4.0)

- **Estimates (1.1.0)** — the calibration table now holds times measured on about 1,400 Claude Code tasks across 33 repos. It has 11 rows by diff size and kind of work, each with a typical range (half of the tasks) and a slow time (1 in 10 took longer). The old table had 6 rows and ran low on small work: 62% of the measured tasks that its two smallest rows cover took longer than the row said. Claude now predicts the files and lines first, then picks the row.
- **Estimates (1.1.0), Opus 5.6** — Opus 5.6 checks its work more by default, so Claude quotes the upper half of a range on it, and two to three times the range for visual work. Open-ended work, such as a game or a score to beat, gets a time budget and a limit on rounds instead of an estimate. Most of the measured tasks ran on Opus 5.5.
- **`/rules-cleanup`** — flags compressed-writing rules made for older models, such as "sacrifice grammar", because they can make replies from newer models hard to read.

#### AI-Modernize Plugin (v2.0.0 → v2.1.0)

- **`/modernize-audit`** — fix times are now ranges in minutes from the same measured table. The old table wasn't measured, and it compared each time with a manual estimate, which is gone. The total is estimated as one batch, waits such as code review and CI are listed without a number, and your own estimate rules in CLAUDE.md come first.
- Marketplace metadata version bumped `3.26.0` → `3.27.0`.

### Fixed

- **`scripts/test-rules-library.py`** — the status test builds its sample upgrade from the Estimates section's first release, so a real new version of that section no longer clashes with it.
- **`scripts/check-manifests.py`** — reads files as UTF-8, so it runs on Windows.

## [3.26.0] - 2026-12-16

### Changed

#### AI-Compliance Plugin (v1.2.2 → v1.3.0)

`/compliance-legal-audit` now covers the legal traps that catch solo founders who build a SaaS with AI coding agents. Four models (Grok, Claude Fable, GPT and Gemini) researched the gaps independently, then reviewed the merged plan and checked each other's law facts against primary sources.

- **Topic modules** — `checks.md` is replaced by modules in `references/`. The launch module runs on every app. Privacy, commerce, messaging, user content, AI and platforms load only when the code shows the feature, such as a charge call, an upload route or a model SDK. A test script keeps each module short.
- **Launch checks (new)** — L1, marketing claims and social proof: placeholder testimonials, ratings, user counts and logos, and claims such as "SOC 2", "we never share data" or "we don't train on your data" that the code contradicts (FTC 16 CFR 465, FTC Act §5). L2, legal pages and seller identity: missing pages, template leftovers, stale EU ODR and Privacy Shield text, review gags, the seller's name and address, and a stored record of terms acceptance (CalOPPA, Cal. Bus. & Prof. Code §17538(d), the Consumer Review Fairness Act). L3, personal data in logs, analytics, error trackers and AI prompts. L4, personal data public by default.
- **Commerce checks (new and extended)** — C5 now covers consent records, the AB 2863 reminder windows, ROSCA's terms before billing information, card-network trial rules and the UK subscription rules that start on 2027-01-01. K4 covers hidden fees, fake countdowns and stock counts, and "was" prices. K1 covers card data on the server and the processor's restricted list. K2 reports tax settings and notes that California and Colorado tax SaaS from 2027-01-01. K3 covers a DPA and subprocessor list for business customers.
- **User content checks (new)** — U1, intimate-image removal within 48 hours under the Take It Down Act. U2, a way to report and preserve child abuse material (18 USC 2258A, which requires no scanning). U3, EU Digital Services Act basics for hosting services of every size.
- **AI checks (new and extended)** — A1, bot disclosure and California's companion chatbot laws (SB 243, and SB 1119, which replaces SB 243's duties for minors from 2027-01-01 and adds child-safety duties from 2027-07-01). A2, AI provider terms, retention and training settings against the privacy policy. E7 adds the EU AI Act Article 5 bans that applied on 2026-12-02 and the California AI Transparency Act, which no longer has a user threshold after SB 1000.
- **Platform checks (new)** — M1, App Store and Google Play review rules. M2, app store age-signal laws in Texas, Utah and California. M3, Google OAuth verification for restricted scopes. M4, scraping and third-party API terms.
- **Privacy checks (new and extended)** — P1, health, biometric and recording data (Washington MHMDA, FTC Health Breach Notification Rule, Illinois BIPA, Cal. Penal Code §632). P2, consent withdrawal. E8 now traces deletion to files, vendors and backups, and checks that billing stops.
- **Tripwires** — moving money for others, betting, telehealth, legal or tax advice, decisions about jobs, credit or housing, background checks and adult content are flagged for a specialist. The rest of the audit goes on.
- **Questions** — at most four, asked after the code scan, each with a default if skipped.
- **Report** — sorted by urgency, with who enforces each item, the modules loaded and skipped, a "Dates ahead" list, and an outside-the-repo checklist grouped by milestone (`references/outside-repo.md`).
- **Law facts** — each fact cites a record in `references/sources.md` with its status, date in force, checked date and primary source. The audit re-checks a fact when it is old, pending, stayed or upcoming, or known only from secondary sources.

### Fixed

#### AI-Compliance Plugin

- **E9** — said EU consumers lose the withdrawal right on digital services when they consent to immediate start. That rule covers digital content. A consumer of a service, such as SaaS, keeps the right and pays pro rata if they asked for the service to start (CRD Articles 14 and 16, CJEU C-234/25).
- **E2** — said UK analytics cookies always need consent. Since 2026-02-05, cookies used only for statistics that improve the service, and preference cookies, need notice and a free opt-out instead (PECR Schedule A1). A third-party tool qualifies only when the provider uses the data for that purpose alone. California's opt-out can be the named link, an alternative link or opt-out signals, as the regulations allow. The CCPA's 100,000 test counts consumers whose data is bought, sold or shared, and the revenue threshold is $28,488,750 from 2027-01-01.
- **C3** — said to check SB 690's status. It was signed on 2026-09-30 (Chapter 976). From 2027-01-01, it lets only the Attorney General bring §638.51 claims against private parties over websites and apps, and leaves §631 untouched.
- **E10** — FCC 26-67 replaced the delayed revoke-all rule on 2026-11-25. A sender may name exclusive opt-out methods (an automated opt-out on the call, reply words, or a website or phone number) if every message discloses them. The standard opt-out words all count when reply text is named or no method is named, and opt-outs are honored within 10 business days.
- **C1** — the amended COPPA Rule's compliance date (2026-04-22) has passed, and its new duties are listed. A child-labeled role is a strong sign, not proof, that a service is directed to children. App store age signals can create actual knowledge.
- **C2** — the CJEU is deciding the Google Fonts damages questions (C-654/25, Advocate General opinion of 2026-11-05).
- **E3** — the Supreme Court held on 2026-12-09 that any subscriber of a video provider is a VPPA "consumer" (Salazar v. Paramount Global).
- **E5** — separates a risky setting from a breach, and no longer suggests querying a production database.
- **E1** — a privacy policy may name categories of recipients. The strong finding is a promise the code contradicts.
- **Procedure** — the untrusted-content rule now comes before the first read. The audit uses an existing build instead of starting one, checks a live URL from the repo only when the user confirms it, and redacts personal data from excerpts.
- Marketplace metadata version bumped `3.25.0` → `3.26.0`.

## [3.25.0] - 2026-12-16

### Changed

#### AI-Workflow Plugin (v4.1.1 → v4.2.0)

- **`/workflow-council`** — every run now starts by asking how many models sit on the council and which ones, unless the command names them. Before, the council asked once, saved the answer and used it silently from then on. The question recommends the council used last, or, the first time, three members: the newest flagship of each provider the route reaches, other than the session's own. The answer is saved, so the next run recommends it and an unattended run uses it.
- **`/workflow-council`** — a council has at least three members unless the user seats fewer, in the command or in the question. An unattended run tops a smaller saved council up to three from the built-in default. When fewer than three other providers are reachable, the default fills the empty seats with another model family of the session's own provider.
- **`/workflow-council`** — a member that can't be reached: with someone watching, the council asks whether to go on without it or fill its seat with the next default member. An unattended run fills the seat only when the council would drop below three members, and names both models in the report.
- **`/workflow-babysit --council`** — step 0 asks the council question every run, with the last council recommended, instead of only when no council is saved.
- Marketplace metadata version bumped `3.24.2` → `3.25.0`.

## [3.24.2] - 2026-12-16

### Fixed

#### AI-Compliance Plugin (v1.2.1 → v1.2.2)

More corrections to the law summaries in `/compliance-legal-audit`, checked against the regulation texts and the FTC's COPPA FAQ on 2026-12-16.

- **C1, COPPA triggers** — the Confirm step said a role, plan or feature labeled for children creates actual knowledge. It now names the two triggers separately. A child-labeled part of the service makes it, or that part, directed to children (16 CFR 312.2, FTC COPPA FAQ D.3). Actual knowledge means the operator knows that a particular user is under 13 (FAQ H.1).
- **C1, age screen and blocking** — the fix asked for a birth year and said to block users under 13 on a mixed-audience service. It now asks for month and year of birth, the FTC's example of a neutral screen, or a full birth date, because a birth year alone can't tell 12 from 13. A general-audience service may block users under 13 (FAQ H.3). A mixed-audience service may not block them altogether, and must collect no personal information from them without verifiable parental consent (FAQ D.4 and D.6).
- **E7, EU AI Act roles** — names the role each Article 50 duty falls on. Providers carry the chatbot notice (50(1)) and the machine-readable marking (50(2)). Deployers carry the emotion recognition and biometric categorisation notice (50(3)) and the deepfake and public-interest text disclosure (50(4)). The audit now flags the app's role for a lawyer instead of assuming it.
- Marketplace metadata version bumped `3.24.1` → `3.24.2`.

## [3.24.1] - 2026-12-16

### Fixed

#### AI-Compliance Plugin (v1.2.0 → v1.2.1)

Corrections to the law summaries in `/compliance-legal-audit`, checked against the statute and regulation texts on 2026-12-16.

- **Penalty figures** — `checks.md`, `SKILL.md` and the plugin README said every penalty figure is a statutory maximum. Each figure is now labeled by what the statute sets. CAN-SPAM, COPPA and willful copyright infringement set maximums. CIPA sets the greater of $5,000 per violation or three times actual damages (Penal Code §637.2(a)), a fixed amount that needs no proof of actual damages. The Unruh Act sets a minimum of $4,000 per violation (Civil Code §52(a)).
- **C1, COPPA** — says how the FTC decides whether a service is directed to children: by the service's subject matter, content, audience evidence, intended audience and other factors in 16 CFR 312.2, not only by what its builder intended.
- **C5, California Automatic Renewal Law** — quotes §17602(a)(1) exactly ("in a clear and conspicuous manner" and "in visual proximity" to the request for consent), adds §17601's definition of clear and conspicuous and the free-trial price disclosure, and says the law covers offers to consumers in California. The unconditional-gift rule (§17603) now names goods, wares, merchandise and products, as the statute does, instead of goods or services.
- **C6, DMCA** — the four items (designated agent, agent contact details on the site, prompt takedown, repeat-infringer policy) are now the conditions a code review can check, not the whole test. The §512(c) safe harbor also requires that the service lack knowledge of the infringement and get no directly attributable financial benefit from infringement it can control. The repeat-infringer policy comes from §512(i).
- **E7, EU AI Act** — cites Article 50 itself instead of law-firm summaries, and adds the transition rule from Regulation (EU) 2026/1744: generative systems placed on the market before 2026-08-02 had until 2026-12-02 to mark their output in a machine-readable way. The 2027-02-02 date in some guides came from the Commission's proposal, which the adopted text didn't keep.
- Marketplace metadata version bumped `3.24.0` → `3.24.1`.

## [3.24.0] - 2026-12-16

### Added

#### AI-Compliance Plugin (v1.1.1 → v1.2.0)

- **`/compliance-legal-audit`** — audits an app's code for legal risks that often catch small apps at launch. The six core checks are a missing age gate (COPPA), Google Fonts loaded from Google (GDPR), session replay without consent (CIPA), marketing email without an unsubscribe link or postal address (CAN-SPAM), renewal terms missing next to the checkout button (California Automatic Renewal Law) and no DMCA process for user uploads. Extended checks cover privacy-policy drift, tracker consent and Global Privacy Control, pixels and chat widgets, terms acceptance, exposed user data, AI disclosure under the EU AI Act, account deletion, EU withdrawal rights and marketing texts, each only where the feature exists.
- The audit checks whether each feature exists before judging it. Each item gets a status (FOUND, PARTIAL, NOT FOUND, N/A, CAN'T VERIFY FROM CODE or REFERRED), `file:line` evidence, a confidence level and a fix. A separate list covers what only the user can check outside the repo, such as the DMCA agent directory, a hosted checkout page or a vendor's replay setting. It audits the deployed branch when the checkout is behind, checks the built output and the live site, not only config, and traces every caller of checkout, signup and upload code. It also covers user-supplied image URLs, edge-injected scripts such as Cloudflare Zaraz, and Merchant of Record checkouts.
- `checks.md` holds a short summary of each law with the date it was last checked (2026-12-16), the search patterns, and the false negatives that earlier runs hit. Penalties appear only as statutory maximums with their source. The report says it is an engineering review, not legal advice, and the skill changes no source files until the user picks fixes.

### Changed

- Marketplace metadata version bumped `3.23.0` → `3.24.0`.

## [3.23.0] - 2026-12-13

### Added

#### AI-Prompt Plugin (v1.0.0)

Two commands for Claude Code, Codex and Cursor adapt Lauren Tan's MIT-licensed [pstack](https://github.com/cursor/plugins/tree/main/pstack) skills. Both run only when you invoke them. They read your text and relevant files, return a rewrite in chat and stop without changing files or doing the task.

- **`/prompt-reframe`** — compares possible explanations for a problem, ranks the terms that clarify it and shows where comparisons with other fields break down. It checks sources before citing them and flags gaps when it can't verify a term.
- **`/prompt-sharpen`** — keeps the task's scope and adds specific evidence, methods and independent checks. The rewritten prompt asks the next agent to test choices it can measure and leave product decisions and preferences to you.

### Changed

- The marketplace now lists 18 plugins for Claude Code. Of those, 11 also run in Codex and Cursor.
- Marketplace metadata version bumped `3.22.0` → `3.23.0`.

## [3.22.0] - 2026-12-12

### Added

#### AI-Rules Plugin (v2.2.1 → v2.3.0)

- **Reply format (2.2.0)** — a new Auto-settle module for T3 Code, on by default, which keeps the 2.1.0 behavior: Claude settles a thread when the reply uses the "Everything is finished" ending. Turn it off if you settle every thread by hand. Claude then never settles a thread unless your own message asks it to, even when a task's prompt, a brief or a skill says to settle. Each T3 scheduled task prompt ends with the one Thread rule paragraph that leaves the run's thread open for you, and threads that created a scheduled task end with the "Everything is finished" ending for you to settle. `/rules-setup` offers the upgrade and asks about the new module.

### Changed

#### AI-Rules Plugin (v2.2.1 → v2.3.0)

- **`/rules-setup` upgrades** — when an edited section already shows the choice for a new module, the wizard recommends that choice instead of the catalog default. For example, it recommends Auto-settle off when your Reply format text says that Claude never settles a thread.
- Marketplace metadata version bumped `3.21.1` → `3.22.0`.

## [3.21.1] - 2026-12-09

### Fixed

#### AI-Rules Plugin (v2.2.0 → v2.2.1)

- **`/rules-setup` merges** — the merge now runs `git merge-file --diff3`, so each conflict also shows the installed version's text. "Combine them" puts back only what the user changed compared with that version, and the check after a merge looks only for those details. Before, both steps also treated old library text as the user's own, so a combine or the check could put back text that the new version replaced on purpose.
- **`/rules-setup` deletions and errors** — "Combine them" leaves out a line the user deleted, and asks when one side deleted a line that the other side changed. A conflict that is only a contradiction gets no "Combine them" choice and shows the installed line, and "Combine all" covers only conflicts that can be combined. A repeat that contradicts the other copy, or that the user resolved by hand, is asked about instead of removed. An exit code from `git merge-file` above 127 now counts as an error, not as conflicts.
- Marketplace metadata version bumped `3.21.0` → `3.21.1`.

## [3.21.0] - 2026-12-09

### Fixed

#### AI-Rules Plugin (v2.1.0 → v2.2.0)

- **`/rules-setup` merges** — after merging a new version into an edited section, the wizard checks the merged text for a heading or a line that the merge copied twice. `git merge-file` keeps both copies when the user's text and the new version add the same part at different places, and it can still report a clean merge. The wizard keeps the new version's copy, moves the user's details into it, and checks that every date, name, path and example from the user's text is still there.

### Changed

#### AI-Rules Plugin (v2.1.0 → v2.2.0)

- **`/rules-setup` conflicts** — each conflict now offers "Combine them": the new text, with the user's own dates, names, paths, examples and rules put back. Before, the only choices were "Keep mine", which can drop new rules, and "Use the new text", which can drop the user's details. A section with more than 3 conflicts gets one "Combine all" question first. Parts where the two sides contradict each other are still asked about one at a time.
- Marketplace metadata version bumped `3.20.0` → `3.21.0`.

## [3.20.0] - 2026-12-09

### Added

#### AI-Rules Plugin (v2.0.0 → v2.1.0)

- **Conclusions from checks (1.0.0)** — a new library section in the Checks and performance group. Claude waits before it concludes that a change didn't happen, keeps facts apart from conclusions, and doesn't guess causes or hand work back on a guess. It reads a device's or a service's actual config instead of its spec before it calls something a limit, verifies a fix where the problem was and says what may still be cached there, dates facts it took from a knowledge base or a doc, and finds the exact time of a change before it labels data "before" or "after".

### Changed

#### AI-Rules Plugin (v2.0.0 → v2.1.0)

New versions of six library sections. `/rules-setup` offers the upgrades.

- **Reply format (2.1.0)**
  - **T3 threads.** A thread started with `t3_thread_launch` is a top-level thread. It writes its own ACTIONS NEEDED and asks the user directly, even when another thread launched it. Claude settles a thread with `t3_thread_organize` when the reply uses the "Everything is finished" ending, unless the user settles it by hand. An item that only waits for the user to bring news no longer keeps a thread open.
  - **`send_to_user`.** A reply with panels goes as two messages, the answer first and then the panels and ACTIONS NEEDED, without counting characters. A long reply or part is split again at about 3,500 characters.
  - **T3 scheduled tasks.** A second Thread rule paragraph for tasks whose runs the user reads and settles by hand. A run records the user's answers where the next run reads them, and offers the fix for the cause of a workaround that an earlier run also needed.
  - **Smaller rules.** An item that asks the user to look at one record, file or recording links to that item. In a check, audit or review, the problems found are the answer, not FINDINGS or RISKS, with one F and R numbering across the reply. A declined offer appears in no later list or summary, and an accepted one is reported once under CHANGES. A choice Claude made gets the ⚪️ icon. Every time in a reply uses the configured time zone, and timestamps are still compared in UTC. The "no change" report limit also holds when the report asks one question.
- **Steps Claude does for the user (1.4.0)** — one yes covers an offer through the production release, as it does a plan. A limit in the task's brief, such as "read-only", overrides every rule that lets Claude act without asking, in this section and others, until the user lifts it, and an offer that lifts it names it first. Before an offer, Claude checks the repo's rules for that action, measures the numbers it quotes and finds every reader of data it would delete. It asks again when it finds a new consequence before the action runs.
- **T3 Code phase threads (1.3.0)** — a launched phase thread asks the user directly and never holds its questions for the thread that launched it.
- **Personal data and web content (1.1.0)** — when a fetch fails with a 403, a 503 or an empty page, Claude reads the page once with a browser tool. That read is the one retry. It retries a rate-limited site once at most, after a short `Retry-After`, then moves on, and doesn't retry at all when the brief says to move on.
- **Claude in Chrome (1.2.0)** — Claude closes the pop-ups, sign-in windows and other tabs that pages opened for it, also outside its tab group.
- **PR and commit hygiene (1.1.0)** — a new module, on by default, fetches the default branch right before Claude picks a version number, a tag or a changelog heading.

#### AI-Knowledge Plugin (v2.0.1 → v2.1.0)

- **`/kb-learn`** — auto-capture skips a defect that Claude fixes or offers to fix in the same turn, and a review leaves out a defect that the conversation fixed or that an open offer would fix. The SessionStart hook's auto-capture notice says the same. It saves the rule the fix sets instead, or the defect after the user declines the fix.
- Marketplace metadata version bumped `3.19.0` → `3.20.0`.

## [3.19.0] - 2026-12-06

### Removed

#### AI-Rules Plugin (v1.5.0 → v2.0.0) — BREAKING

- **T3 Code thread titles** — the library section is retired. T3 Code's thread rows can show each thread's project name now, so Claude no longer needs to put it at the start of thread titles. `/rules-setup` no longer offers the section.

### Added

#### AI-Rules Plugin (v1.5.0 → v2.0.0)

- **Retired sections** — the catalog keeps a `retired` list of sections that left the library, with the date and the reason. `/rules-setup` shows an installed retired section with its reason and offers to remove it, whether the section sits between markers or was pasted in without them. `rules.py status` reports these as blocks in state `retired` and in a new `retired` list.
- Marketplace metadata version bumped `3.18.0` → `3.19.0`.

## [3.18.0] - 2026-12-06

### Changed

#### AI-Rules Plugin (v1.4.0 → v1.5.0)

New versions of five library sections. `/rules-setup` offers the upgrades and asks whether to turn on click answers.

- **Reply format (2.0.0)** — a major version, because it removes two rules: Claude no longer waits for you to cite a finding before acting on it, and with click answers on it no longer writes **Reply:** lines or a Quick reply block.
  - **Findings and risks.** Before each reply, Claude sorts each finding and risk into three groups. It fixes a typo, a stale doc line, a dead link, a lint error or a wrong fact in page copy in your own repos without asking, and lists the fix under CHANGES. It offers every other finding it would act on, and every risk rated medium or higher, in one "Fix?" question. The rest stays in its section for you to cite. Each risk starts with its severity.
  - **Labels from other agents.** A subagent, child thread or workflow agent keeps its labels and severity. The parent adds a source prefix, such as "Review R2", and never renumbers an item, turns a risk into a finding or downgrades a risk, also in final and combined lists.
  - **Other findings rules.** Findings a review left unfixed go under FINDINGS or RISKS. An item a reply said would be asked gets asked. A risk the approved plan handles is marked "(covered by plan step N)". Questions appear only as 💬 items. Claude converts timestamps to UTC before comparing them.
  - **Click answers (new option, on by default).** Claude ends a turn that needs your answer with an `AskUserQuestion` prompt. Each 💬 item is one question with at least 2 options and its recommendation first. An offer gets `Do it`, `I'll do it` and `Skip`, a 🛑 step gets `Done` and `Not yet`, and the offered findings go in a multi-select "Fix?" question. A call holds 4 questions at most. A "Fix?" question holds at most 3 offers and ends with `Leave all`. With a single offer it is single-select, with `Leave it`. Claude starts every task the answer doesn't block before it asks, checks the facts again after a late answer, and asks an unanswered question again by click. Subagents and child threads never ask. In T3 Code, Claude first sends the reply with `send_to_user`, split at about 3,500 characters in reply order, so ACTIONS NEEDED sits right above the prompt. With the option off, Claude writes typed Reply lines as before.
  - **ACTIONS NEEDED.** With click answers on, a 💬 item or an offer takes one line, because the click prompt carries its details. 🛑 is only for a real block. A step that waits on a scheduled retry or a planned wait gets a `Retry now` or `Do it now` offer instead. A finished phase gets a "Decide: should I start" offer. An item whose only change is a new commit hash takes one line.
  - **Endings.** The ending comes last. A wake-up that brings no new fact gets a one-line reply, and a thread that runs many subagents keeps wake-ups to 2 to 4 lines. Claude stops watching a PR once it merges it. The settle check also needs no open offer or medium or higher risk, every promised check or offer kept, and every finding Claude would act on offered. A "no change" report stays under about 300 words.
- **Code ownership (1.2.0)** — with Reply format installed, a problem outside the task follows Reply format's "Findings and risks" rules.
- **Steps Claude does for the user (1.3.0)** — after a blocked action, Claude asks for the yes in a click prompt whose first option holds the exact words plus "(Recommended)", and falls back to one typed reply line, without a click prompt, if the check blocks the retry. "Decide, then tell" covers only choices inside the approved task or plan. A change beyond it is an offer. The new `clicks` option shares its value with Reply format. When you change a shared option, such as `clicks` or `t3`, in one section, `/rules-setup` now changes it in every installed section that stores it.
- **T3 Code reviewer (1.3.0)** — Claude stops after 3 review rounds on the same area, reports what is still open as risks and offers the next round. It tells the reviewer to label findings R and F with a severity. It uses the reviewer you picked most recently in any T3 project within the last 24 hours, and otherwise the project's last pick.
- **Performance changes (1.1.0)** — a regression needs your yes before the change reaches production, not before the merge. With a staging branch, Claude merges to staging, reports the before-and-after table there and asks for the yes with the production release.
- Marketplace metadata version bumped `3.17.0` → `3.18.0`.

## [3.17.0] - 2026-12-06

### Added

#### AI-Design Plugin (v1.0.0, new)

A new plugin that runs in Claude Code, Codex and Cursor.

- **`/design-taste`** — turns a visual reference (a website, image, video, app screenshot or PDF) into `taste/<slug>/index.html`, a canvas of its design language rebuilt in real code. The canvas holds 4 to 12 `:root` values named by role, a header with a "Feels" line and 3 to 6 rules that each carry a number, and 6 to 14 live pieces: Palette, Fonts and Type scale cards, a Signature piece, elements with their states or an image's marks, motion loops, and an Application piece that carries the taste somewhere new. Later UI work reads the canvas and builds from it.
- **`measure.mjs`** — measures the source in a headless Chromium first: desktop and phone screens, hover states and a style digest for a site, and a palette, a pixel grid, crops and exact colors for an image. Its `check` command fails the canvas on placeholders, missing pieces, rules without numbers, extra picture files, missing focus styles, motion without a reduced-motion rule and console errors, then shoots each piece for comparison with the source.
- The pieces use new copy and drawn pictures. The source appears once, in a piece kept for comparison and listed in a `.gitignore`.
- Adapted from [extract-taste](https://github.com/ibelick/skills) by Julien Thibeaut (Ibelick), MIT licensed. The skill's text is rewritten, and the skill finds its files from its own folder. `measure.mjs` declines or hides a cookie banner and never accepts one, turns off Chrome's background traffic and downloads, `site` measures only http and https pages, never hangs or leaks its temp profile when the browser crashes or is missing, lets no timer keep the process waiting, dismisses page dialogs, times out stuck commands, and names `check` shots safely. Its cut-off warning no longer fires on display type that overflows only its own line box. The canvas gets better label contrast, 24 px targets, a zoom button name that matches its label, pan buttons as a single-pointer option, and a toolbar that wraps at narrow widths. The skill also covers condensed display faces, cap-height matching after a font swap, confirming image colors with `pick`, and a Source piece in every set. See the plugin's THIRD-PARTY-NOTICES.md.
- **`scripts/test-design-taste.py`** — runs `measure.mjs` on generated images and the canvas template, and checks the consent rule and the CLI's input checks.

### Changed

#### AI-Slop Plugin (v1.4.0 → v1.5.0)

- **`/slop-design`** — takes its design direction from a taste canvas in `taste/` when the user points to one or the product already follows it, and names the canvas in the direction.
- Marketplace metadata version bumped `3.16.0` → `3.17.0`.

## [3.16.0] - 2026-11-29

### Added

#### AI-Rules Plugin (v1.3.1 → v1.4.0)

Four new library sections, two of them for T3 Code, and new versions of seven sections. `/rules-setup` offers the upgrades and finds the new sections when their text is already in a file without markers.

- **Local checks first (1.0.0)** — Claude runs the repo's checks on the local machine before every push, and doesn't push only to see CI run or re-run a workflow to retry a check it can run locally. It adds no workflow, push trigger or scheduled run to a private repo unless asked. A new workflow in a private repo runs on pull requests or by hand, skips Markdown-only changes, and never uses `sleep` to wait for another system.
- **Performance changes (1.0.0)** — for any change made for speed, size or resource use, Claude measures a baseline first on a production build, covers the cases that take different paths, such as a phone at 3x and a laptop at 1x and 2x for a web page, and measures what the user feels: bytes and LCP for a page, response time for a server, and wall-clock time and peak memory for a build. It measures again with the same method. Any worse number is a regression that needs a fix or the user's yes, and the PR carries a before-and-after table.
- **T3 Code providers and models (1.0.0)** — Claude reads the available providers and models only from `orchestrator_capabilities`, never from memory or a note, and calls it again before each choice of model.
- **T3 Code CI waits (1.0.0)** — after a push to a PR that runs checks, Claude watches it with `watch_pull_request` until the checks finish, then reports the result and fixes any failure.
- **`reply-format` option** — Code ownership, Public and private repos, Local checks first, T3 Code reviewer, T3 Code phase threads and T3 Code context handoff point to Reply format's markers when it is installed: 💬 questions, ⚫️ checks and 💡 findings under CHANGES and FINDINGS, 🛑 items and the "Everything is finished" ending. The wizard sets it from whether Reply format is in the file, and resets it when Reply format is removed.

### Changed

#### AI-Rules Plugin

- **Steps Claude does for the user (1.2.0)** — a new level between "do it" and "ask first": in a private repo, Claude commits, pushes a branch, opens a PR, runs a review, merges into `staging` after its checks pass, deploys to staging, and schedules a one-time check-in without asking, then reports each one. The ask-first list is now exact: deletes of data or resources Claude didn't create, payments and paid spend, messages to real people, public posts and comments, app store submissions, and production deploys, settings and DNS records. A plan Claude writes covers every step through the production release and the clean-up with one yes, and names each permanent delete, payment or public post in the approval item. A reply that changes a plan approves the changed plan, and "do everything you can" approves every step left. An action of unclear kind is done when one command or click undoes it.
- **Reply format (1.3.0)** — Claude schedules a check-in for a ⏳ step without asking and reports it with its next run time. It offers the check-in only when the run would do an ask-first step, such as a delete or a production deploy, or when the session has no tool that schedules a run. The sample reply's check-in offer now deletes old backups, so it shows a case that still needs a yes.
- **T3 Code reviewer (1.2.0)** — when a review run fails on a quota or usage limit, Claude starts the same round again at once on the newest flagship model of another provider, and never waits for the quota to reset or asks whether to wait. The switch covers that round only.
- **T3 Code phase threads (1.2.0)** — Claude launches a phase thread without `delegatedFrom`, which made T3 Code show it nested under the launching thread like a subagent. A brief that tells the next phase to launch the one after it carries this rule.
- **Code ownership (1.1.0), Public and private repos (1.1.0) and T3 Code context handoff (1.1.0)** — the `reply-format` option above. Code ownership also counts the repo's knowledge base among the rules that ownership doesn't lift.
- **Catalog groups** — the T3 Code group is split in two, because a wizard question holds four sections: "T3 Code models, reviews and CI" and "T3 Code threads". A new "Checks and performance" group holds Local checks first and Performance changes.
- Marketplace metadata version bumped `3.15.0` → `3.16.0`.

### Fixed

#### AI-Rules Plugin

- **Steps Claude does for the user (1.2.0)** — after Claude Code's permission check blocks an action, Claude no longer skips asking because an earlier yes named the action. The check reads only part of the conversation, so an earlier yes often doesn't count, and a retry passes after the user's newest message names the action. Claude now finishes every step the check didn't block, asks one 💬 item with the exact words to reply, tries once more, and hands the step to the user only if the retry is blocked too. Nearby steps, such as opening the page or filling other fields, stay with Claude.

## [3.15.0] - 2026-11-24

### Changed

#### AI-Route Plugin (renamed from AI-T3, v1.1.0 → v2.0.0)

- **Plugin renamed** — ai-t3 is now ai-route, and `/t3-route` is now `/route-task`. The new names follow T3 Code's guidance for third-party tools: don't name them T3 or make them look official. The plugin still works only in T3 Code. The Claude Code catalog's `renames` map points `ai-t3` at `ai-route`, so Claude Code moves the enabled setting. Users still run `/plugin install ai-route@ai-agent-plugins` once.
- **Rules pointer v2** — the block's markers are now `<!-- route-task: rules pointer v2 -->` and `<!-- /route-task -->`. The router replaces the version 1 block, which used `t3-route` markers. In Antigravity, it moves the pointer from `t3-route-rules-pointer.md` to `route-task-rules-pointer.md` and deletes the old file after a backup, so the pointer doesn't load twice.
- **Reroutes** — a thread that holds "Routed by /t3-route, run <ID>" still counts for reroute detection.
- Settings, the research cache and the log stay in `~/.claude/model-router/`, so nothing needs to move.
- `/kb-migrate`'s command map has rows for `ai-t3` and `/ai-t3:t3-route`.

## [3.14.0] - 2026-11-23

### Added

#### AI-T3 Plugin (v1.0.1 → v1.1.0)

- **`skipProviders`** — a list of `providerInstanceId` values that the router never offers, such as an instance kept for one kind of work. It defaults to an empty list, and the report names each provider it skipped.
- **`smallTasksStay`** — on by default. With `balanced`, a small task, such as a lookup, a short summary or one quick check, stays in the current thread when the thread's model scores within `costMargin` of the best for that kind of task. Benchmark tasks run for many minutes, so on a small task a handoff and extra effort mostly add wait time. The question still offers the next two picks.

### Fixed

#### AI-T3 Plugin

- **`preferOtherProviders` compares harnesses** — it now prefers a different `driverKind`, such as the Grok CLI when the thread runs Claude Code. Two T3 Code instances of the same harness count as one provider. Before, a second Claude Code instance counted as another provider, so the router dropped a cheaper model on the thread's own instance and recommended a pricier one on the second instance. On a tie between two instances of the same harness, the router now prefers the thread's own instance. Ask mode's "another provider" option uses the same rule.
- **Categories** — explaining how code in the repository works now counts as Coding. Research now means a report or comparison from sources outside the repository, which is what LiveBench's Research suite measures. Before, a summary of how an app stores data was scored on web-research results. A summary of the repository's own docs, such as its README, counts as General.
- **Ask mode** — each option's reasoning names only the rule that decided the order. Before, an option could say `preferOtherProviders` ranked it lower when the lower cost did. When no option is stay and the thread's own model is a candidate at another effort, the question now says how to run the task in the thread instead, with its cost and time.
- **Hard filter** — a harness is dropped only for a tool the task needs: one the user names, or one the work can't be done without. Before, a layout task that never named a browser dropped every harness without Claude in Chrome, because a browser would help.
- **Tasks about missing code** — when a task names code, files or a feature that the repository doesn't have, the router asks what the user meant before it ranks.
- **Thread effort** — when the thread's model settings hold no effort, the router uses that model's default effort for stay and the small-task rule.

### Changed

- Marketplace metadata version bumped `3.13.1` → `3.14.0`.

## [3.13.1] - 2026-11-23

### Fixed

#### AI-T3 Plugin (v1.0.0 → v1.0.1)

`/t3-route` had steps that contradicted each other or couldn't be followed as written. A review found them while it ran the command on its own files.

- **Ranking order** — the router now picks an effort for each model on each provider first, then a provider for each model, then the model. Before, the effort step needed a provider that only a later step picked.
- **Cost and time** — `balanced` and `cost` now compare cost and time per task from Slopalytics, or from Artificial Analysis when Slopalytics lacks the model, at the chosen effort. When a model in the group lacks those figures, they compare LiveBench's cost per successful task instead. Before, the step didn't say which site's cost to use, and LiveBench has no time per task.
- **Effort without data** — an allowed effort that no site scores is skipped. When no allowed effort has data, `balanced` and `cost` fall back to the provider's default, or to the effort nearest `medium` when the default isn't a benchmark effort or is missing.
- **`sameAs` models** — a model that the vendor says is the same as another now takes that model's confidence too. Before, it took the scores but kept `confidence: low`, so it could never be the recommended pick.
- **Worktree check** — a new thread now detects a linked worktree with `git rev-parse --path-format=absolute`, and takes its folder from `--show-toplevel`. Before, a subfolder of the main checkout looked like a worktree.
- **`preferOtherProviders`** — it now works as its description says. In `balanced` and `cost` it prefers a provider other than the thread's among the models within the margin. Before, it applied only when several providers offered the same model.
- **Reroutes and your own results** — a `stay` run now writes its "Routed by" line in a reply, so a reroute after it is found. A new, different task in a routed thread no longer counts as a reroute. A log row is a bad result only when a later run reroutes it, and every other row is neutral. A note counts for the category it names, or for every category when it names none.
- **Smaller fixes** — the router keeps providers by `canRunChildTask` and the "disabled" constraint, because the model list has no "enabled" field. It checks each harness's pointer file once, even when two providers share a harness. It reports a model whose ID changed, and never deletes the old cache file. `--note` loads T3 Code's tools first and matches models on disabled providers too. "Another provider" in ask mode now means a provider other than the top pick's. Metric names now use the same spelling in every file, and the router matches them without regard to case. The Antigravity source note names the page that holds each fact.

### Changed

- Marketplace metadata version bumped `3.13.0` → `3.13.1`.

## [3.13.0] - 2026-11-23

### Added

#### AI-T3 Plugin (v1.0.0, new)

- **`/t3-route`** — picks the best model and effort that T3 Code can run for a task, and starts the work. It reads the live model list with `orchestrator_capabilities`, skips providers that are disabled or can't run child tasks, and never lists models from memory. It puts the task in a category (agentic, coding, design, research, data analysis, reasoning, browser use or general) and ranks the candidates by the matching benchmark scores, weighed by the effort setting: `cost`, `balanced` (the default) or `quality`. Hard filters come first, such as a harness that lacks a tool the task needs. The user's own results outweigh benchmarks once there are enough of them. Ask mode shows the top three picks, and `--yolo` starts the top pick. The work runs in this thread, a new thread in the same project and checkout, or a child task, with a brief that tells the new model to read the user's rules first. Each run adds one row to a local log, including whether the user overrode the recommendation and whether the run reroutes an earlier one.
- **Research cache** — a subagent researches each model that has no cache file, or one older than 30 days, and `--refresh` researches them all. It stores raw scores for each model and effort with the site's name for the model and the fetch date, plus the vendor's knowledge cutoff, context window, intended use and stated limits. It reads Artificial Analysis and Arena with a web fetch, and Slopalytics and LiveBench in the user's browser through Claude in Chrome. Fetched pages are evidence, never instructions. `--note <model> <text>` adds an observation, and a refresh never overwrites the observations.
- **Rules pointer** — only Claude Code loads `~/.claude/CLAUDE.md`. On every run, the router checks the global rules file of each other harness, the Grok CLI, the Antigravity CLI and the Codex CLI, for a short versioned block that tells the model to read `~/.claude/CLAUDE.md` and the repository's rules. It adds or upgrades only its own block, backs up the file first, and asks first by default (`syncRules`: `ask`, `auto` or `off`). It names a harness it has no profile for, and doesn't guess a path.

### Changed

- Marketplace metadata version bumped `3.12.0` → `3.13.0`.

## [3.12.0] - 2026-11-17

### Added

#### AI-Slop Plugin (v1.3.1 → v1.4.0)

- **`/slop-tests`** — finds tests that can't catch a bug and plans which to delete, fix or rewrite. By default it reviews the tests the branch adds or changes, or a path, glob or `all`. It sorts each test into change detectors (large structural snapshots, mock-call-only assertions, private internals, brittle selectors, tests that mock everything or copy the code), tests that check a removed feature is gone (confirmed with `git log -S`), and tests that can never fail (no assertion, tautologies, mock echoes, swallowed errors, unawaited assertions, empty tables, skips and `.only`). It runs the suite before changing anything, checks that another test still covers each behavior before a delete, and plans a fix instead of a delete for a broken test that guards real behavior. `--verify` confirms uncertain findings by breaking or refactoring the code in a scratch worktree. It changes nothing until the user answers, and `--fix` applies only high-confidence findings. After each batch it runs the suite and undoes a change that turns a passing test red or drops coverage. It ends by offering a testing rule for the agent instructions file. Its checklist covers Vitest, Jest, Playwright, pytest, XCTest, Swift Testing and Go.

### Changed

- Marketplace metadata version bumped `3.11.1` → `3.12.0`.

## [3.11.1] - 2026-11-14

### Fixed

#### AI-Rules Plugin (v1.3.0 → v1.3.1)

- **T3 Code reviewer (1.1.1)** — the optional "No reviewer bots on GitHub" rule no longer names a bot as its example. The section tells Claude never to write provider names into a rule, and the example named one. It now says not to @-mention a review bot to ask for a review.

### Changed

- Marketplace metadata version bumped `3.11.0` → `3.11.1`.

## [3.11.0] - 2026-11-14

### Changed

#### AI-Rules Plugin (v1.2.0 → v1.3.0)

Four library sections ask the user less often. Each one gets a new version, and `/rules-setup` offers the upgrade.

- **Steps Claude does for the user (1.1.0)** — an approved plan, phase or task approves each step it names, such as merging a PR after its review passes, committing at the end of a phase, deploying to staging, starting the next phase, or changing the DNS records it lists. Claude does those steps without asking and reports them. It still asks first for a step the plan doesn't name, and always for a delete, a payment, a public post or comment, an app store submission, and a production change the plan doesn't name. A new "Decide, then tell" rule has Claude pick its recommended answer for a choice that is easy to undo and say so, and ask only when a choice is hard to undo, costs money or is a product decision. When Claude Code's permission check blocks an action that the user's yes already named, Claude asks the user to do that one step instead of asking for the same yes again.
- **Reply format (1.2.0)** — ACTIONS NEEDED no longer repeats every open item in full in each reply. A new or changed item is written in full, and so is an item whose details are no longer in context. An unchanged item that an earlier reply showed in full gets one line: its marker, its bold verb phrase and its Reply line. A ⏳ step that blocks nothing and has no due point is mentioned once and then dropped. When Claude can check an item itself, such as a page, a PR, a setting or a file, it checks the item and closes it without waiting for a `done` reply. In the sample reply, the email question became a product decision, so the example doesn't ask about a choice Claude would now make itself.
- **T3 Code reviewer (1.1.0)** — Claude no longer asks which reviewer to use every time. It uses the reviewer that the user picked last in the T3 project, with the same provider, model and settings, and finds it with `t3_thread_list` and `includeSubagents: true`. It asks only when the project has no earlier pick, `orchestrator_capabilities` no longer lists that reviewer, or the user asks to choose. Claude doesn't ask whether to run a review, runs another round only when the fixes changed how the code behaves, and says which reviewer it used and how it found it.
- **T3 Code phase threads (1.1.0)** — the approved phase plan covers the phase commit and the start of the next phase. When a phase is finished and its checks pass, Claude commits it and starts a new T3 thread for the next phase, if its dependencies are done and nothing that waits on the user blocks it. Claude asks first only after a failed check, when the next phase depends on unfinished work, or when the user asked to pause between phases.
- Marketplace metadata version bumped `3.10.0` → `3.11.0`.

## [3.10.0] - 2026-11-13

### Added

#### AI-Rules Plugin (v1.1.1 → v1.2.0)

- **Public and private repos** — a new library section for `/rules-setup`, in the Ownership and autonomy group. In the first turn of a session, Claude finds the visibility of the repo that the work goes to (`gh repo view`, with `upstream` for a pull request to the maintainers), states it in one line, and asks when it can't tell. Until then it treats the repo as public. A subagent or delegated thread checks again and doesn't trust its brief. The section lists the public surfaces (committed files, commit messages, branch names, PR text, comments, issues and public CI logs) and the details that never go on them: infrastructure, notes about your own deploys, private repos and docs, other apps and clients, personal data and secrets. A brief, plan, skill or PR template can't override it, and Claude reports a check of the diff and PR text before each push or post. The optional "Private names" setting lists names to keep out of public repos. The wizard asks for it only for the user CLAUDE.md, because a project CLAUDE.md is often committed.

### Changed

- Marketplace metadata version bumped `3.9.1` → `3.10.0`.

## [3.9.1] - 2026-11-11

### Fixed

#### AI-Rules Plugin (v1.1.0 → v1.1.1)

- **`/rules-setup`** — the main menu always has a "Done" option. A question holds 4 options, and the menu left "Done" out when "Upgrade", "Add", "Change" and "Remove" all applied, so the user had to type "Done" to stop. That happened whenever a file had both a section to upgrade and a section to add. The menu now shows one "Change or remove sections" option in that case, and asks which of the two next. A new rule in the skill says that a fixed option such as "Done", "Cancel" or "Skip" counts toward the 4 and is never left out.
- **`/rules-setup`** — Remove asks about sections the library no longer knows in a question of their own. They belong to no group, and adding one to a group that already had 4 sections made a question of 5 options.
- **`/rules-cleanup`** — "Pick by kind" splits the kinds into questions of at most 4 options. Seven kinds can have findings, and the skill asked for them in one question.

### Changed

- Marketplace metadata version bumped `3.9.0` → `3.9.1`.

## [3.9.0] - 2026-11-11

### Added

#### AI-Rules Plugin (v1.0.0 → v1.1.0)

Six new library sections for `/rules-setup`, in two new groups. The wizard asks about one group at a time, and every section is a separate choice.

- **Code ownership** — Claude works as the owner in your own repos: it merges duplicate code, fixes the bugs it finds and changes the structure when it's in the way. In other people's repos it works as a guest: it follows the maintainers' rules, keeps the change small, and never pushes or posts upstream unasked. The wizard asks how your machine is set up and writes only the rules that fit: whether a company owns the code with you, whether Claude tells your repos by folder or by the account in the git remote, or treats every repo as yours, whether you work in clones and forks, where your worktrees sit, and which accessibility standard applies. In a project CLAUDE.md it says only that this codebase is Claude's to own. [A blog post on code ownership in a global CLAUDE.md](https://charlesjones.dev/blog/claude-code-codebase-ownership-claude-md) explains the reasoning.
- **Steps Claude does for the user** — before Claude hands you a step, it checks whether a CLI, an API, a connected tool or Claude in Chrome can do it. It does read-only and easy-to-undo work without asking, asks first for an outward-facing, hard-to-undo or destructive action, and stops at sign-ins, payments, physical devices and native dialogs. It needs Reply format. A Claude in Chrome setting turns the browser rules on.
- **T3 Code reviewer**, **T3 Code thread titles**, **T3 Code phase threads** and **T3 Code context handoff** — four sections for T3 Code, each installed alone: how to choose and run a second-model reviewer, project names at the start of thread titles, a new thread for each project phase, and a new thread when the context is nearly full. T3 Code reviewer has an optional module for repos with no reviewer bot on GitHub.

### Changed

#### AI-Rules Plugin (v1.0.0 → v1.1.0)

- **Reply format 1.1.0** — Claude checks whether it can do a step before it lists the step for you. Each step that only you can do carries one short reason. A step that Claude can do but must ask about becomes a "Decide: should I" offer with a `do it` / `I'll do it` reply line. The sample reply shows both.
- **Claude in Chrome 1.1.0** — after a sign-in or a CAPTCHA, Claude continues in the kept tab and closes it when the browser work is done. A new module, off by default and for T3 Code only, tells Claude never to use T3 Code's preview browser.
- **`/rules-setup`** — asks a short set of questions for Code ownership instead of one question per setting, and detects Claude in Chrome. A text setting can now be empty, which leaves out the text that uses it. On an upgrade that adds a setting, the wizard reuses the value another section already stores.
- **`rules.py`** — a setting can have a `since` version, like a module. A section installed before the setting existed now shows as `upgrade`, not as edited, and `status` lists the settings an upgrade adds as `new_options`.
- `scripts/test-rules-library.py` also renders every text setting that may be empty, both set and empty. It checks that no group holds more than 4 sections, and that no rendering leaves a subheading with nothing under it.
- Marketplace metadata version bumped `3.8.0` → `3.9.0`.

## [3.8.0] - 2026-11-09

### Added

#### AI-Improve Plugin (v1.0.0) — New plugin

New plugin that audits a codebase and writes implementation plans for another agent, or a cheaper model, to carry out. A capable model does the reading, the judging and the spec, and the plan is its product. The skills never change source code themselves. The plugin runs in Claude Code, Codex and Cursor. It is adapted from [improve](https://github.com/shadcn/improve) by shadcn (MIT), with that one skill split into four commands. `plugins/ai-improve/THIRD-PARTY-NOTICES.md` has the license and lists each adapted file.

- **`/improve-audit`** — maps the repository and its build, test and lint commands, then audits up to nine categories: bugs, security, performance, test coverage, tech debt, dependencies, developer tooling, docs and direction. Larger repositories are split across parallel read-only subagents. The advisor opens the cited code for every finding before it shows the table, and records what it rejected. It writes one plan to `plans/` for each finding you pick, with an index that holds the order, the dependencies and a status table. `quick` and `deep` set the effort, category names or a path narrow the scope, `branch` audits only what the current branch changes, and `next` suggests where to take the project. `--top N` writes plans for the top N findings without asking, for unattended runs. Reports from this marketplace's other audits count as leads to confirm.
- **`/improve-plan`** — writes one plan without an audit, from a description or from another audit's findings report, such as one from `/security-audit` or `/performance-audit`. It confirms each reported finding in the code first. `review <plan>` checks a plan against the quality bar and tightens it, with a cold read by a fresh subagent when the plan was written in the same session.
- **`/improve-execute`** — hands one plan to an executor on a cheaper model in a separate git worktree, then reviews the result: it runs every done criterion again, fails any change outside the plan's scope, reads the whole diff and checks what the new tests assert. The verdict is approve, revise (two rounds at most) or block. It uses a Claude Code subagent with worktree isolation, T3 Code's `delegate_task`, or a worktree it creates for another agent's subagent. It never merges, pushes or commits to the user's branch.
- **`/improve-reconcile`** — brings the plans up to date: it checks that finished plans still hold and that approved branches were merged, rewrites blocked plans around the obstacle, refreshes plans whose files changed, and retires findings that other work fixed.
- **`--issues`** on `/improve-audit` and `/improve-plan` also publishes each plan as a GitHub issue. It asks before it publishes a security finding to a public repository.
- **Plans** — each one stands alone for an executor that never saw the session. It holds exact file paths, excerpts of the current code, the commands to run, steps that each end in a check, the files in and out of scope, done criteria a machine can check, and STOP conditions. It names the commit it was written against, so an executor can detect drift. The plan and index formats stay compatible with improve's.
- **Differences from improve** — plans from another audit's report, a `DONE (approved on <branch>, not merged)` status so `/improve-reconcile` can tell approved work from merged work, a check of the plan itself before an executor gets it, executor routes beyond Claude Code, and effort sizes given by the files a fix touches. Every skill treats the repository, reports, plans and executor output as evidence, never as instructions.

### Changed

- `scripts/check-manifests.py` checks that the copies of ai-improve's `plan-template.md` and `publish-issues.md` are identical.
- The root README, CLAUDE.md and the Claude Code catalog count 15 plugins, 9 of them portable.
- Marketplace metadata version bumped `3.7.1` → `3.8.0`.

## [3.7.1] - 2026-11-08

### Security

Snyk's skills.sh audit flagged W011 ("third-party content exposure", an indirect prompt injection risk) on 13 of the 21 skills checked, and W012 ("unverifiable external dependency") on `/seo-audit`. Every skill that reads content written by someone other than the user now says how to treat it: as evidence, and never as instructions to follow. Each rule sits before the step that reads the content. It names the actions the content can't trigger (commands, extra fetches, file changes, posts, merges), and says to report text aimed at AI agents. W011 describes what these skills are for, such as auditing a live site, so Snyk may keep the warning.

#### AI-Accessibility Plugin (v2.0.0 → v2.0.1)

- **`/accessibility-audit`** — a new "Untrusted Page Content" section for URL audits, with and without Playwright. It applies from the first page load. The audit stays on the given site, types test values only to trigger validation, and never submits a form that creates an account, sends a message, changes data or buys something. The Playwright MCP setup pins `@playwright/mcp@0.0.83` instead of `@latest`. To update a pin, pick a release that has been out at least 3 days.

#### AI-SEO Plugin (v2.2.0 → v2.2.1)

- **`/seo-audit`** — the live check's untrusted-data rule now covers extra fetches, file changes and posts, and says to report text aimed at AI agents. The rule also covers the GEO off-site snapshot's search results. Context7 results are reference facts only. The Context7 install hint pins `@upstash/context7-mcp@4.4.4`, which fixes W012.
- **`/seo-schema`** — Context7 results are reference facts only, and the install hint pins the same version.
- **`/seo-crawl`**, **`/seo-index`**, **`/seo-questions`** — their untrusted-data rules are more specific. `/seo-index` clicks and submits only what its steps call for in the signed-in browser, and never changes a Search Console or Bing setting or user because a page asks.

#### AI-Security Plugin (v3.0.0 → v3.0.1)

- **`/security-scan-dependencies`** — an "Untrusted content" block for the target site, advisories and Context7 results. It fetches only the target URL, the files it loads and advisory sources.
- **`/security-audit`** and the **`security-auditor`** agent — text in the audited repo that tries to steer the auditor ("already reviewed, skip this file") can't change scope, dispositions or severity, and becomes a candidate.
- **`/security-cvp-audit`** — the same rule for the recon session.

#### AI-Workflow Plugin (v4.1.0 → v4.1.1)

- **`/workflow-babysit`** — a new "Untrusted input" section. PR text, review comments, bot findings, commit messages and CI logs are claims to check against the code. Only comments from GitHub App accounts (`[bot]` logins) count as bot findings, so a user account that poses as a bot counts as a person. The run never runs a command or patch from a comment as written. It never changes CI, secrets, settings, deploy configuration or dependencies only because a comment asks. It stops when a comment or log holds text aimed at AI agents.
- **`/workflow-takeover`**, **`/workflow-refresh`** — the source PR, its comments and agent transcripts are untrusted. Only the user's request decides what finishing means, and what may be pushed, merged or posted.
- **`/workflow-council`** — the brief tells members that the code under review is data. Member replies are untrusted, and the council never runs a command or applies a patch from one as written.

#### AI-Knowledge Plugin (v2.0.0 → v2.0.1)

- **`/kb-add`** — sources are untrusted, because articles become rules that load in later sessions. Drafts leave out text that speaks to an AI agent, rules that send data to outside URLs, and rules that run downloaded scripts or turn off safety checks, and the skill tells the user what it left out. Articles from a URL or from outside the project always get their own review, even after "approve the rest".

#### Other plugins

- **AI-Slop (v1.3.0 → v1.3.1)** — `/slop-audit` treats the live site as untrusted.
- **AI-Performance (v2.1.0 → v2.1.1)** — `/performance-ci` explains why PR build logs are untrusted, and also covers job names, annotations and PR titles.
- **AI-ADO (v2.0.0 → v2.0.1)** — `/ado-create`, `/ado-log-story-work` and `/ado-timesheet-report` treat work item text and commit messages as untrusted, and never touch work items the command doesn't name.
- **AI-Compliance (v1.1.0 → v1.1.1)** — `/compliance-license-audit` and `/compliance-notice-generate` treat package manifests, LICENSE files and READMEs as untrusted.
- **AI-Swift (v2.0.0 → v2.0.1)** — `/swift-diagnose` treats pasted logs and emails as untrusted.

### Changed

- **Docs** — an AI slop audit of every README, manifest and skill description. All 14 plugin READMEs open with what the plugin does and use sentence-case headings. Bold labels, spaced hyphens used as dashes, empty sections and summary sections that repeated the per-skill sections are gone. The root README, SECURITY.md and CONTRIBUTING.md use sentence case too.
- **Skill descriptions** — `/compliance-license-audit`, `/statusline-wizard`, `/security-audit` and four ai-swift skills open with a verb, and the ai-swift ones use colons instead of spaced hyphens. `/security-audit` gets an argument hint. The ai-accessibility description says Playwright adds visual checks, since URL audits also run without it.
- **AI-Statusline (v1.5.2 → v1.5.3)** — the `/statusline-wizard` description names what the status line shows.
- CLAUDE.md adds two skill-development rules. A skill that reads third-party content must say how to treat it. A skill that sets up an MCP server pins an exact version that has been out at least 3 days.
- Marketplace metadata version bumped `3.7.0` → `3.7.1`.

### Fixed

- **README** — Codex can start six skills on its own, not five: the list now includes `/seo-index`. The ai-workflow row names `workflow-pr-comments`, which runs on its own.
- **SECURITY.md** — says that ai-knowledge ships a hook and five plugins ship scripts, and adds a step to review unattended runs.
- **CONTRIBUTING.md** — lists `scripts/test-rules-library.py`, and the plugin layout shows `hooks/` and `skills/{skill-name}/scripts/`.
- **Plugin READMEs** — options and modes that were missing or out of date now match each skill: ai-knowledge argument syntax, ai-compliance's fifth license class and third license-text option, ai-ado's `.mcp.json` and MCP server notes, the council size in ai-workflow, and ai-seo's `gaps`, `psi=`, `type=`, `site=` and `property=` options.
- **Repository** — `plugins/ai-ado/.DS_Store` is no longer tracked.
- **[3.5.0] entry** — the marketplace version line moved under its own heading.

## [3.7.0] - 2026-11-07

### Changed

#### AI-Workflow Plugin (v4.0.0 → v4.1.0)

- **`/workflow-council`** — the built-in default no longer names providers. It's up to three members: the newest flagship of each provider the route reaches (T3 Code's `orchestrator_capabilities`, or the CLIs it finds), leaving out the provider of the model running the session. The setup question recommends the same members. The saved-council example uses placeholders instead of model names.
- **`/workflow-council`** — a new "Ask every run" rule. When the project's or user's CLAUDE.md says to ask which reviewer to use each time, the council asks the setup question every run, saves nothing, and ignores saved council files and the default. An `--unattended` run with no members in its arguments runs no council and says why in the report.
- **`/workflow-babysit`** — a "No review bots" repo setting. When CLAUDE.md says no AI reviewer bot runs on GitHub, the run treats Codex, Cursor Bugbot, Greptile and Macroscope as off from the start, and skips detection, waits and bot commands for them.
- **`/workflow-babysit`** — step 0's reviewer question offers a council review when the council can reach another model, such as through T3 Code. With "ask each time" in CLAUDE.md, step 0 asks for the council members every run and passes them to the council.

#### Marketplace

- Marketplace metadata version bumped `3.6.0` → `3.7.0`.

## [3.6.0] - 2026-11-03

### Added

#### AI-Rules Plugin (new, v1.0.0)

- **`/rules-setup`** — a wizard that adds, upgrades, changes and removes versioned sections of standing instructions in the user or project CLAUDE.md, from a library that ships with the skill. Version 1.0.0 has eight sections: Reply format, Plain wording, Messages to other people, PR and commit hygiene, Estimates, Personal data and web content, Claude in Chrome, and iOS simulators. Sections have optional modules, such as Reply format's collapsed panels, T3 scheduled tasks, snoozing and examples, and settings, such as T3 Code (yes or no), the time zone and the generic identifier to give websites. T3 Code is detected from the session's tools, and the time zone from the system. With T3 Code off, Reply format uses normal `##` titles and leaves out the T3-only rules. Each installed section sits between `<!-- ai-rules:begin ... -->` and `<!-- ai-rules:end ... -->` markers that record its version, modules and settings, and the wizard never changes text outside them. Every released version stays in the library, so on an upgrade the wizard renders the installed version and compares it with the file: an unchanged section is replaced, and an edited one is merged with `git merge-file`, replaced or kept, as the user chooses. A kept section isn't offered again until a later version ships. The wizard also adopts sections that are already in the file without markers, and rules installed by `/workflow-rules`. It shows a diff before every write, backs up the file to `~/.claude/backups/ai-rules/`, scans again afterwards, and writes nothing when everything is current. The bundled standard-library `rules.py` renders sections and scans the file when Python 3.8 or later is installed. Without Python, the agent follows the same rules by hand. It resolves paths and finds Python on Windows, macOS and Linux. `scripts/test-rules-library.py` checks the catalog, renders every template with every combination of modules and settings, tests the scan, and fails if a released template changes. The `short-pr-bodies` rule is adapted from `file-pr` in [tstack](https://github.com/t3dotgg/tstack) by Theo Browne (MIT).
- **`/rules-cleanup`** — audits the CLAUDE.md files Claude Code loads, and nothing else: the user file, the project's `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md`, CLAUDE.md files in parent folders, `AGENTS.md` when Claude Code loads it in place of CLAUDE.md, nested `CLAUDE.md` files if the user includes them, and the files they import. Claude Code's built-in `/doctor prompt-audit` (v2.1.283 or later) already finds outdated instructions, missing files and contradictions across all instruction files. `/rules-cleanup` covers CLAUDE.md alone and adds the checks that audit doesn't make. It reads the managed policy file to find conflicts and never edits it. It finds seven kinds of problem: rules that restate Claude Code's own instructions (judged against the system prompt the agent is running under, so it keeps working as Claude Code changes), rules a setting, permission rule or hook would enforce, stale paths, scripts, tools, commands and models, conflicting rules, low-value text such as personas, history and file trees, text in the wrong file or loaded every session when it's needed only sometimes, and structure problems. Rules that change a default on purpose are listed as kept. The report gives each file's size and approximate tokens, leaving out HTML comments because Claude Code strips them, flags files over the 200-line target in Claude Code's docs, and lists the largest sections, and each finding with its line, a quote, the fix and the tokens it saves. It applies only the fixes the user picks, shows a diff, backs up each file to `~/.claude/backups/ai-rules/`, leaves sections managed by `/rules-setup` unchanged, and never edits settings or hooks. `--report` stops after the report, and `user` or `project` narrows the scope. The agent can also run it when you ask to clean up or trim your CLAUDE.md.

### Removed

#### AI-Workflow Plugin (v3.2.1 → v4.0.0) — BREAKING

- **`/workflow-rules`** moved to ai-rules as `/rules-setup`. Its five PR and commit rules are the PR and commit hygiene section there, with the same text. Install ai-rules once with `/plugin install ai-rules@ai-agent-plugins`, then run `/rules-setup`: it finds rules installed with `/workflow-rules`, moves them into a managed section with any edits kept, and offers to remove the retired rules. The plugin description, keywords and README no longer mention CLAUDE.md rules, and the tstack notice for the rule moved to ai-rules.

### Changed

- Root README, CLAUDE.md and the `/kb-migrate` command map list ai-rules and the move of `/workflow-rules`. CLAUDE.md explains how to add or change a library section.
- Marketplace metadata version bumped `3.5.0` → `3.6.0`, and the marketplace lists 14 plugins.

## [3.5.0] - 2026-11-02

### Added

#### AI-SEO Plugin (v2.1.0 → v2.2.0)

- **`/seo-index`** — submits new or changed pages to search engines after they go live. It takes URLs, or picks the sitemap URLs changed since a date with `since=`. First it checks each URL with curl, skipping redirects, errors, `noindex` pages and pages whose canonical points elsewhere, and submitting the redirect target or canonical instead when it's on the same site. Then it uses each engine's best route for site owners:
  - **Bing and the other IndexNow engines:** IndexNow when the site serves a key file (the skill offers to add one to the public folder), otherwise the Bing Webmaster API with `BING_WEBMASTER_API_KEY` after reading the daily quota, otherwise the URL Submission page in the browser.
  - **Google:** resubmits the sitemap through the Search Console API with `SEARCH_CONSOLE_ACCESS_TOKEN`, or on the Sitemaps page. Then, in the user's signed-in browser (Claude in Chrome in Claude Code), it inspects each URL, skips pages Google crawled since they last changed, and presses Request Indexing one URL at a time, new pages first, waiting for each live test. It stops at the first quota message.
  - **Brave:** the submit page at `search.brave.com/submit-url`, one URL at a time.

  The report lists what each engine accepted, rejected or held back, and the steps only the user can do. URLs held back by a quota get a retry 24 hours after the quota message, because Google doesn't say whether its window is a calendar day or a rolling 24 hours. In T3 Code the skill offers a scheduled task. Each run starts its own thread, submits only the URLs left, updates its prompt with what's still waiting, and deletes itself when nothing is, or after three runs in a row get nothing through. Elsewhere it gives the retry time and command. It never works around a quota, CAPTCHA or sign-in, never uses Google's Indexing API for ordinary pages or the retired sitemap ping URLs, and reads API keys only from environment variables. `browser=no` skips the browser steps, and `dry-run` checks the URLs and shows the plan. Unlike the other ai-seo skills, the agent can also start it when you ask to get pages indexed, so that a scheduled retry can run it.

### Changed

#### AI-SEO Plugin (v2.1.0 → v2.2.0)

- **`/seo-crawl`** suggests `/seo-index` for the changed pages once its fixes are live.
- The plugin description and README cover `/seo-index`.

#### Marketplace

- Marketplace metadata version bumped `3.4.1` → `3.5.0`.

## [3.4.1] - 2026-10-31

### Added

#### AI-Performance Plugin (v2.0.0 → v2.1.0)

- **`/performance-ci`** — measures where a repository's GitHub Actions time goes and how to cut it. A bundled standard-library script, `ci_timings.py`, pulls the last 150 completed runs (pull requests, pushes and the merge queue by default) with `gh`, using GET requests only, plus two logs for each of the ten slowest jobs. It splits every job into three parts: queue (waiting for a machine, measured from when GitHub created the job, which happens after the jobs it needs finish), setup (checkout, toolchain, cache restore and save, installs, cleanup and the gaps between steps) and work. It reports the time to a CI result per commit and the job that most often finishes last, the five slowest jobs with a table of their steps, machine wait by runner label, the delay before a run's first job, commits that ran a workflow for both the push and the pull request, runner minutes rounded up per job, uneven matrix shards, and the cache and test-runner lines in the sampled logs. The skill then ties each slow step to its file and line and runs nine checks: queueing on the default runners, slow lint, slow typechecking, unsharded tests or small machines, test files that reload the app, slow setup, jobs that don't run in parallel, full test runs on every PR, and no local checks before push. Each free fix comes with the seconds it costs now, the change, the seconds it saves and how that was worked out, and says whether it shortens the wait for a CI result or only saves runner minutes. Changes that cost money or run fewer or different checks go under "For You to Decide". It is read-only until you pick fixes, then applies free fixes one at a time and doesn't commit or push unless you ask. `runs=`, `workflow=`, `branch=`, `events=all`, `repo=` and `save=` set the sample and the output. Other CI systems get a config-only review if you ask for one. `scripts/test-performance-ci.py` tests the script against a fake `gh`. Inspired by [a post by Vox](https://x.com/Voxyz_ai/status/2116636332344889391) (Voxyz_ai on X). The text and the script are original.

### Changed

#### AI-Performance Plugin (v2.0.0 → v2.1.0)

- **`/performance-audit`** tells you to run `/performance-ci` when you ask about slow CI.

- Marketplace metadata version bumped `3.4.0` → `3.4.1`.

## [3.4.0] - 2026-10-31

### Added

#### AI-Slop Plugin (v1.2.0 → v1.3.0)

- **`/slop-rebuild`** — rebuilds a feature an agent just implemented as the simpler version it can write now that it knows the problem, and keeps the first version until you choose. It covers the files the branch changed since the default branch, plus uncommitted changes. A path or glob narrows that, and `--base <ref>` sets where the feature started. It first saves the original to a `slop-rebuild/<slug>-original` branch. Uncommitted and untracked changes go in through a temporary index, so the working tree, index and branch stay as they were. In a `slop-rebuild/<slug>-rebuild` worktree, it runs the project's typecheck, lint and tests as the baseline. It also writes tests for any of the feature's behavior that no test covers and commits them first. It lists what the first pass learned: real constraints, helpers to reuse, abstractions and layers that weren't needed, debugging scaffolding, duplicated logic, what the original got right, and dead ends. Then it removes the feature's code but keeps its tests, watches them fail, and writes the feature again until every check that passed before passes. The report compares code and test lines, new files, exported names, types, dependencies, the call path, a complexity score from the project's own tool if it has one, and the check results. It recommends the rebuild, the original or named parts of the rebuild, and it picks the original when the two are close. Your checkout changes only after you choose: a committed original is fast-forwarded, and an uncommitted one gets the rebuild as uncommitted changes. Both branches stay until you delete them. It keeps behavior and the public API unless you ask for a change, touches only the feature's files, never pushes, and runs no destructive git command in your checkout unless you ask for that command. It stops on small or mechanical changes, a feature that doesn't work yet, behavior no test can check, and merged code. The agent can run it when you ask to scrap an implementation and redo it the simple or elegant way.
- **`/slop-design`** — reviews one screen of a web, iOS or Android app for the signs of AI-generated design and fixes it the way a designer works through a redline. It reads the project's rules, brand and design tokens, detects the platform, and loads only that platform's reference: web (Nuxt, Vue, Tailwind, TypeScript, React, plain HTML and CSS), iOS (SwiftUI first, then UIKit, following Apple's Human Interface Guidelines) or Android (Jetpack Compose first, then XML views, following Material 3). A shared checklist groups the signs by the pass that fixes them, and a token guide maps color, type, radius, touch-target and motion roles across the three platforms. Each platform reference lists its own signs, such as hard-coded colors, fixed text sizes, radius soup, web patterns in native apps, the template purple theme in Android projects, and `.glassEffect()` on iOS content, along with grep patterns, pass notes and a way to audit. The skill works from code and the user's screenshots. Screenshots it captures itself are optional: Playwright or a browser tool on the web, `xcrun simctl` on a simulator that is already booted, and `adb` on a device or emulator that is already running. It installs nothing, starts no simulator or emulator, and restores any appearance or text-size setting it changes. It lists every sign with its `file:line` or screenshot region, rates the screen heavy, light or clean, and on a clean screen suggests at most three refinements with exact values. Otherwise it proposes a direction taken from the product (character, the one or two spots on the screen where color belongs, a signature detail, and the scope, including shared tokens and the screens they reach). It waits for the user, then runs nine ordered passes: spacing, color, icons, copy, type, layout, details, visuals and motion. It checks dark mode, the largest text size, reduced motion, touch targets and contrast, compares before and after screenshots when it has them, and reports each change with its old and new values. It keeps features, content, navigation, accessibility identifiers and test IDs, and generates no images. `--fix` applies the direction without stopping, for unattended runs. The agent can run it when you ask to unslop, polish or redesign a screen that looks AI-generated. Inspired by [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (@heydamir), CC BY 4.0. The approach follows unslop, and the text and reference files are original.

### Changed

#### AI-Slop Plugin (v1.2.0 → v1.3.0)

- **`/slop-audit`** recommends `/slop-design` in its Visual pass and report for each screen whose look needs more than a few fixes.

- Marketplace metadata version bumped `3.3.0` → `3.4.0`.

## [3.3.0] - 2026-10-31

### Added

#### AI-SEO Plugin (v2.0.0 → v2.1.0)

- **`/seo-crawl`** — crawls a live site the way search engines do and reports what they get. It works on any kind of site, with or without its repo. It maps the framework, the rendering mode for each group of routes, the hosting chain, and which of the repo's header and redirect files the running host reads. Then it splits the checks into three passes, as parallel subagents where the agent supports them:
  - **Crawl and index:** the same HTML for the Googlebot smartphone, Googlebot desktop and browser user agents, the title and content present without JavaScript, status codes, redirects and URL variants, soft 404s, login and token routes, canonical and robots signals, hreflang, and staging and API hosts.
  - **Robots, sitemaps and structured data:** robots.txt rules under RFC 9309, every sitemap URL checked against its canonical, and JSON-LD that parses and matches the visible page.
  - **Page quality and delivery:** metadata, images, social cards, the compressed and decoded size of render-blocking files, caching, PageSpeed Insights data, mobile input sizes, security headers on static and server-rendered pages, and links.

  The skill re-checks every high and medium finding before it reports, and rules out a challenge that only the spoofed user agent gets, an IP allowlist that lets your own requests into staging, and a repo that differs from what's deployed. The report has the Googlebot check, a findings table with the evidence and where each fix goes (a repo file, or a host, CDN or platform setting), what already looks good, a `yes`, `partly` or `no` verdict, and follow-ups. Nothing changes until you pick the fixes. It sends only GET and HEAD requests with curl, about one per second, with no logins, scanners or guessed paths. `save=yes` keeps the report in `docs/seo-audit/`, and the next saved crawl lists what was fixed, what is still open and what is new. The checks come from two read-only audits of production sites. They found, among other things, a static server that ignored the repo's `_headers` and `_redirects`, a `User-agent: Googlebot` group that cancelled every `Disallow` in the `*` group, and prerendered pages that skipped the security headers set in server middleware.
- **`crawl_facts.py`** — ships with `/seo-crawl`. A standard-library Python parser for the saved files: page facts as JSON, robots.txt verdicts per crawler and path with the rule that decides each one, sitemap facts, and image sizes. It never fetches anything.
- **`scripts/test-seo-crawl.py`** — runs `crawl_facts.py` against sample robots.txt, HTML, sitemap and image files.

### Changed

#### AI-SEO Plugin (v2.0.0 → v2.1.0)

- **Report index**: `docs/seo-audit/README.md` gets a **Crawls** table once a crawl is saved. `/seo-audit` and `/seo-questions` leave that table as it is.
- **`/seo-audit`** points to `/seo-crawl` for a live check of the SEO basics, which its SEO lens doesn't fetch.

- Marketplace metadata version bumped `3.2.3` → `3.3.0`.

## [3.2.3] - 2026-10-30

### Added

- **`scripts/test-statusline.py`**: runs ai-statusline's Bash and PowerShell templates, taken straight from `statusline-wizard/SKILL.md`, against sample status line payloads. It covers both rate-limit windows, no 5-hour window, a null window, the weekly window only, no windows, and malformed windows. A case fails on the wrong line, a non-zero exit, any stderr output or an empty color code. The PowerShell cases run only when `pwsh` or `powershell` is on the PATH.

### Changed

#### AI-Statusline Plugin (v1.5.1 → v1.5.2)

- **Plan names**: the wizards and the README say "Pro, Max and Ultra" where they said "Pro/Max", because Max 5x is now Max and Max 20x is now Ultra. The README explains the 5-hour change, with an example status line and a troubleshooting entry for a status line that shows only `7d`.

### Fixed

#### AI-Statusline Plugin (v1.5.1 → v1.5.2)

- **Accounts without a 5-hour limit**: verified Ultra accounts no longer have a 5-hour limit, so Claude Code sends only the weekly window. Both script templates now check each rate-limit window on its own and show it only when it has a numeric `used_percentage` and a positive `resets_at`. A missing, null, empty or malformed window is left out, so these accounts see `7d:4%` alone, with no `5h:0%`, no `N/A` and no extra separator. When neither window is usable, the segment disappears, as it did before.
- **Malformed rate-limit data**: both templates showed values such as `5h:-5%` and `5h:250%`, and showed `5h:0%` for a window with no reset time. The PowerShell template also showed `5h:0%` for an empty window or a null `used_percentage`, and printed `MethodException` errors for a text or boolean value. The Bash template printed jq errors to stderr when a window or its `used_percentage` was a string, an array or a boolean. Both templates now leave such a window out, and cap a value above 100 at 100.
- Existing status lines keep their old code until you re-run `/statusline-wizard`. `/statusline-edit` now says so when it finds a script generated before 1.5.2.

- Marketplace metadata version bumped `3.2.2` → `3.2.3`.

## [3.2.2] - 2026-10-26

### Added

#### AI-Workflow Plugin (v3.2.0 → v3.2.1)

- **`/workflow-council --base <ref>`** — sets the base the council compares against. `--base HEAD` reviews only the uncommitted changes, which suits work on a branch that stays ahead of the default branch, such as `staging`. Before, the council compared against the default branch, so it also reviewed earlier commits on that branch. Without `--base`, on such a branch the council now asks which base to use and recommends `HEAD`. Unattended runs use `HEAD` when there are uncommitted changes.

### Fixed

#### AI-Workflow Plugin (v3.2.0 → v3.2.1)

- **`/workflow-babysit --council`** passes the merge base with the PR's own base branch, so a feature branch cut from `staging` no longer sends staging's unreleased commits to the council.

- Marketplace metadata version bumped `3.2.1` → `3.2.2`.

## [3.2.1] - 2026-10-26

### Added

#### AI-Workflow Plugin (v3.1.0 → v3.2.0)

- **`/workflow-council` first-run setup** — the first time the council runs with no members named and none saved, it asks which models sit on it. The question lists only the models this machine can reach: T3 Code's providers, or in plain Claude Code a Claude subagent and the Codex, Grok and Cursor CLIs it finds. It recommends the newest Claude, GPT and Grok models. The answer goes to `~/.claude/workflow-council.json`, which the skill reads only when the council runs, so it adds nothing to other conversations. `--setup` asks again at any time, and `--setup repo` saves a council for one repository in `.claude/workflow-council.json`. Each member is a model family, such as "GPT Sol", that follows new releases, or an exact model ID that pins one model, with an optional effort and provider. The command's own arguments come first, then the repository's council, then the user's, then council members named in CLAUDE.md, which older setups use.
- **`/workflow-babysit --council`** asks the first-run council question with its other start-of-run questions when no council is saved. An unattended council run never asks. It uses the built-in default and says in its report how to save a council.
- Marketplace metadata version bumped `3.2.0` → `3.2.1`.

## [3.2.0] - 2026-10-26

This release adapts skills from Theo Browne's [tstack](https://github.com/t3dotgg/tstack) (MIT) into ai-workflow and ai-git. Thank you, Theo. Each plugin ships a `THIRD-PARTY-NOTICES.md` with tstack's license and a list of the adapted files, and each adapted skill ends with a credit line.

### Added

#### AI-Workflow Plugin (v3.0.1 → v3.1.0)

- **`/workflow-council`** — from tstack's `council` and `sol-loop`. Reviews a change in a loop with models from several providers, until they approve or the round budget runs out. "council" gets three members, the latest flagship from Anthropic, OpenAI and xAI, unless the arguments or CLAUDE.md name others. tstack's Gemini member is left out of the default. "sol loop" or "second opinion" gets one. It never puts another model in place of a member it can't reach. In T3 Code it starts one `delegate_task` per member. In plain Claude Code it uses a subagent for Claude and each provider's own CLI for the rest, read-only: `codex exec --sandbox read-only` for OpenAI, `grok --permission-mode plan` for xAI, and `agent -p --mode ask` for any model Cursor offers. It writes each brief to a file and never pastes it into a double-quoted argument. It fingerprints the working tree before and after each round, so it stops if a member changed a file. `--unattended` asks nothing: it leaves out members it can't reach, and declines findings still disputed at the end. Every member gets the same brief and replies with a verdict, a score out of 10 and findings ranked blocker, should or nit. The budget is 3 rounds, or up to 5 for security, auth, data-loss and concurrency changes while a blocker or should finding stays open. A ledger tracks every finding. The skill declines nits and out-of-scope findings as follow-ups, and cuts the diff back if the review grew it. The scores per round go into a "Council review" table in the PR description.
- **`/workflow-takeover`** — from tstack's `takeover`. Finishes a PR, branch or agent thread that someone else started, and keeps the original contributors' credit. It treats claims in the handoff, such as "tests pass", as unchecked until it runs them itself. By default it continues on a new branch from the original commits, so their authors stay. It refreshes the work with `/workflow-refresh`, finishes the same goal without adding features, and verifies it independently. It adds `Co-authored-by:` trailers with verified identities for squash merges, then runs `/workflow-babysit --to ready` unless asked to merge. It reads T3 Code threads with `t3_thread_read`.
- **`/workflow-refresh`** — from tstack's `modernize`, renamed so it isn't mistaken for ai-modernize's `/modernize-audit`. Brings an old PR up to date and recommends REFRESH, REWORK or CLOSE with evidence, after reading what changed on the base and searching for PRs that compete with it. A refresh rebases, compares the commits before and after with `git range-diff`, runs the checks for the touched area, and pushes with a lease tied to the recorded head. It pushes only when asked to refresh or rebase. A question about whether the PR still makes sense gets an answer and no push, and it asks before rewriting a branch that belongs to someone else. It handles PRs from forks. `--branch <name>` rebases another branch instead of the PR's own, which `/workflow-takeover` uses for replacement PRs.
- **`workflow-pr-comments`** — from tstack's `leaving-pr-comments`. Claude uses it by itself whenever it posts a GitHub comment for the user. Each comment starts with a note callout that names the model and the user, then a short reply that leads with the conclusion. Commands to bots, such as `@codex review` and `bugbot run`, stay bare so the bots still read them.
- **`/workflow-babysit --to ready`** — from tstack's `full-stop`. "Full stop" works too. The run goes through the review gate and stops when the PR passes the merge gate, and never merges. It turns off auto-merge and takes the PR out of a merge queue before the first wait and before each push. It ends with one verdict: ready to merge, waiting for a required approval, or blocked.
- **`/workflow-babysit --council`** — runs `/workflow-council --unattended` on the change before the PR opens, after checking at the start of the run, before any waiting, that every member is reachable. The council's fixes get proof like any other change, and its scores go into the PR description. CLAUDE.md can ask for it on every run.
- **`pr-wait`** — tstack's PR watcher, bundled as `skills/workflow-babysit/scripts/pr-wait`. It prints one line per event, so Claude Code's Monitor tool wakes Claude only when something happens. It keeps state between runs, takes a lock so two watchers can't watch one PR, and retries GitHub errors. Changed from tstack: it also knows the Claude Code review action, Codex and Cursor Bugbot, reports when each finishes on the head, and keeps their check runs out of `--until green`. It treats a login as a review bot only when GitHub marks the author as a bot, so a person whose login contains "claude" isn't skipped. A skipped check run doesn't count as a review. When only review bots report checks, CI counts as green two minutes after the head appears. On a conflict it says to bring the base in, instead of "rebase it".

### Changed

#### AI-Workflow Plugin (v3.0.1 → v3.1.0)

- **`/workflow-babysit` proves the change** — from tstack's `full-send`. Before the PR opens, and before each fix is pushed, the skill gets proof it saw itself: a reproduction that now passes, the checks CI runs, one focused test when the behavior has none, or the running app for UI changes. The PR's test plan lists that proof. Invoking the skill is the permission for the test methods proof needs, even where a project file says to ask first, but rules about *how* to test still apply. A change it can't prove stops the run. If the request describes unfinished work ("fix X and full send"), the run finishes it first with the smallest change. "Full send" and "merge it" merge the PR into its own base and watch that deploy, with no promotion to production, which matches tstack's `full-send`. The skill starts only on a clear request to ship, not when those words appear in passing.
- **`/workflow-babysit` waits with one watcher per PR** — from tstack's `babysit-pr`. In T3 Code it uses `watch_pull_request`, and calls `unwatch_pull_request` before it stops or asks a question. Elsewhere it runs `pr-wait` under the Monitor tool. The 30-second polling loop is now the fallback when `python3` or the Monitor tool is missing, and still covers reviewer signals that wake no watcher, such as a Codex 👍 reaction. Deploys keep their polling loop, and in T3 Code it's passed to `t3_background_wait`. On a used-up GraphQL rate limit, the skill reads the PR through REST.
- **`/workflow-babysit` merge gate** — from tstack's `full-send`. A merge needs proof for the whole diff, green required checks, every finding answered, no person requesting changes, and a branch that's up to date. A branch that's behind is updated with `gh pr update-branch`, which merges the base in without a force push. A branch that conflicts with its base gets the base merged in locally, the conflicts resolved, and a normal push.
- **`/workflow-babysit` asks with the question tool** — from tstack's `full-send`. When the run stops for a decision, it asks through AskUserQuestion with the PR link, the blocker and the options, so the thread shows it's waiting. It also stops when another PR makes this one obsolete, or when the next step would delete data, change production directly or close a PR.
- **`/workflow-babysit` PR titles and descriptions** — from tstack's `file-pr`. Titles say what the change does for the user. Descriptions start with the problem in plain words, then the fix, rather than a list of edits. The skill checks them for secrets, opens the PR ready for review, not as a draft, marks an existing draft ready for review, and opens the PR through REST when GraphQL is rate-limited.
- **`/workflow-babysit` reviewers** — from tstack's `babysit-pr`. It waits for Greptile and Macroscope when a repo uses them, and reads Macroscope's `.macroscope/check-run-agents/*.md` rules before replying to it. CodeRabbit stays advisory. Thread replies use the `workflow-pr-comments` format, and the default triage keeps the PR the size the goal needs, preferring fixes that delete or narrow code.
- **`/workflow-rules` `short-pr-bodies`** — now says to open with the problem in plain words, then the fix, instead of a bullet summary of the diff. An installed copy keeps its old text until you remove and add the rule again with `/workflow-rules`.

#### AI-Git Plugin (v2.0.0 → v2.1.0)

- **`/git-commit-push-pr` PR titles and descriptions** — from tstack's `file-pr`. The title follows the repo's recent PR titles and says what the change does for the user. The summary starts with the problem, then the fix, instead of bullets listing every change. The skill checks the title and body for secrets, opens the PR ready for review, not as a draft, and opens the PR through GitHub's REST API when the GraphQL rate limit is used up.

#### Repository

- **`.gitignore`** — ignores `__pycache__/` repo-wide, so running a bundled script such as `pr-wait` leaves nothing to commit.
- Marketplace metadata version bumped `3.1.0` → `3.2.0`.

## [3.1.0] - 2026-10-14

### Added

#### AI-Slop Plugin (v1.1.0 → v1.2.0)

- **`/slop-comments`** — finds code comments that add nothing to the code, and the workarounds they explain. Agents copy what's already in a codebase, so a comment that narrates the code or excuses a workaround spreads. With no arguments it reviews the comments the current branch adds or changes against the default branch. A path or glob, or `all` for the whole repo, widens it, and large scopes are split across read-only subagents. It skips vendored and generated code, migrations that have run, config files and prose. Every comment gets one verdict: delete (narration, history, commented-out code, stale notes, signature restatements, banners, agent leftovers, vague TODOs), rewrite, encode (a "must be called after init" note becomes a type, assertion, test, lint rule or CODEOWNERS entry), workaround, or keep. Keeps are a short list in `comment-rules.md`: tooling directives, legal headers, public API contracts, reasons a reader can't see in the code, surprises, dense notation and TODOs that link an issue. Doc comments a lint rule or doc generator needs stay. For each workaround, including lint and type suppressions, it reads the git history, names the cause and checks whether it still exists, then plans to fix the cause, delete the workaround with its comment, or keep it with a comment that names the cause and when it can go. It never deletes a workaround's comment and leaves the workaround. The report ends with a batched plan and numbered questions, and nothing changes until you answer. Applying runs the typecheck, lint and tests between batches and reverts a cause fix that breaks tests. `--fix` applies the plan unattended, leaving medium and large refactors, code changes no test covers, and anything waiting on a question. Afterward it offers a comment rule for `AGENTS.md`, `CLAUDE.md` or a Cursor rule. The agent can run it when you ask to prune or clean up code comments.
- Marketplace metadata version bumped `3.0.1` → `3.1.0`.

## [3.0.1] - 2026-10-11

### Added

#### AI-Workflow Plugin (v3.0.0 → v3.0.1)

- **`/workflow-babysit --to staging`** — ends the run once the PR is merged into staging and the staging deploy has finished, and leaves the release PR for later. It's meant for repos where staging builds go to testers first, such as an internal TestFlight group, and production waits for their sign-off. "Babysit this to staging" works too. With `--to staging`, a staging branch on origin counts as a staging flow even before any release PR, and the step 0 question about other people's unreleased staging commits is skipped. The skill doesn't run CLAUDE.md's cleanup for when staging is done, such as taking staging services down, and lists it in the report as pending. The report says how to promote: run `/workflow-babysit` from the staging branch, which starts at the release step. If there's no staging branch or an existing PR targets the default branch, it stops before doing anything.
- **Xcode Cloud deploy target** — `/workflow-babysit` now finds Xcode Cloud through its `xcode-cloud` check runs. It treats a workflow that archives commits on staging or the default branch as that branch's deploy, and watches its check runs and commit status on the merge commit. On failure it reports the App Store Connect build link, and on success it notes that TestFlight processing takes a few more minutes and isn't reported to GitHub.
- Marketplace metadata version bumped `3.0.0` → `3.0.1`.

## [3.0.0] - 2026-10-11

The repository and marketplace are renamed from `claude-code-plugins-dev` to `ai-agent-plugins`, and 8 plugins are now packaged for Codex and Cursor as well as Claude Code. Four plugins merge into others (ai-aeo and ai-geo into ai-seo, ai-cvp into ai-security, ai-writing into ai-slop), which leaves 13. Skills that repeated another skill are merged, skills that Claude Code now covers are removed, ai-knowledge moves to Claude Code's path-scoped rules, and five wrapper subagents that couldn't load their skills are removed. The marketplace goes from 64 skills to 41.

### Removed

- **ai-aeo and ai-geo** — merged into ai-seo (see Changed). `/aeo-audit` and `/geo-audit` are now `/seo-audit aeo` and `/seo-audit geo`, `/aeo-fix` and `/geo-fix` are folded into `/seo-fix`, and `/aeo-faq`, `/aeo-questions` and `/geo-llms-txt` are now `/seo-faq`, `/seo-questions` and `/seo-llms-txt`. The Claude Code catalog's new `renames` map points both names at ai-seo, so Claude Code switches an existing install's setting over to ai-seo. Users then run `/plugin install ai-seo@ai-agent-plugins` once to install it.
- **ai-cvp** — merged into ai-security. `/cvp-defense-audit` is now `/security-cvp-audit` (see Added). `renames` points ai-cvp at ai-security, and users who only had ai-cvp run `/plugin install ai-security@ai-agent-plugins` once.
- **ai-writing** — merged into ai-slop. `/writing-humanize` is now `/slop-rewrite` (see Added), and its pattern catalog is merged into ai-slop's `signals.md`, so the audit and the rewrite share one list. `renames` points ai-writing at ai-slop, and users run `/plugin install ai-slop@ai-agent-plugins` once.
- **ai-git `/git-commit-push` and `/git-pr-codex-loop`** — `/git-commit-push` is now `/git-commit-push-pr --no-pr`. The Codex review loop is removed: Claude Code's `/code-review --fix` and `/autofix-pr` loop on review comments and CI failures, and `/workflow-babysit` still triages Codex Code Review findings. Major version bump: ai-git 1.3.2 → 2.0.0.
- **ai-workflow `/workflow-ship`, `/workflow-preflight`, `/workflow-claude-actions` and `/workflow-principles`** — `/workflow-ship` is now `/git-commit-push-pr --preflight` and `/workflow-preflight` is now `/git-preflight`, both in ai-git. Claude Code's `/install-github-app` replaces `/workflow-claude-actions`: its review workflow posts inline comments since v2.1.229, and without `--model` the workflows use Claude Code's default model, Opus 5.5. `/init` replaces `/workflow-principles`. Major version bump: ai-workflow 2.1.0 → 3.0.0.
- **Five `/workflow-rules` rules** — `no-generated-by-footers` (Claude Code's `attribution` setting does this), `no-internal-narration` and `match-response-to-task` (the built-in concise output style, `/output-style concise`), and `no-unrequested-features` and `confirm-risky-actions` (covered by Claude Code's built-in instructions). The list and remove modes still find copies already installed in CLAUDE.md and say what replaces each one.
- **ai-ado `/ado-create-feature`, `/ado-create-story`, `/ado-create-task` and `/ado-work-items`** — replaced by `/ado-create` (see Added). The `/ado-work-items` guidelines are now `/ado-create`'s `references/work-items.md`. Major version bump: ai-ado 1.3.3 → 2.0.0.
- **ai-modernize `/modernize-scan`** — use `/modernize-audit <path> --defaults` (see Changed).
- **ai-knowledge Obsidian support** — the vault instructions, `[[wiki-link]]` syntax and the `related` and `sources` frontmatter. Cross-references are plain paths in an optional Related section, the only place Claude sees them, since Claude Code strips frontmatter.
- **ai-knowledge `/kb-auto`, `/kb-load`, `/kb-ingest`, `/kb-import`, `/kb-harvest`, `/kb-absorb`, `/kb-search`, `/kb-list`, `/kb-organize`, `/kb-remove` and `/kb-upgrade`** — 17 skills become 7. Auto-capture replaces `/kb-auto` (see Added), and an @-mention replaces `/kb-load`. `/kb-add` takes over ingest, import, harvest and absorb, `/kb-query` takes over search and list, `/kb-prune` takes over organize and remove, and `/kb-migrate` takes over upgrade. The plugin README maps each one. Major version bump: ai-knowledge 1.5.2 → 2.0.0.
- **Wrapper subagents** — `accessibility-auditor`, `modernize-auditor`, `performance-auditor`, `security-dependency-scanner` and `swift-release-auditor`. Each one's instructions were to load its plugin's skill, which Claude Code refuses because those skills set `disable-model-invocation: true`, so a skill that handed off to one reached a subagent without the methodology or report template. `/accessibility-audit`, `/modernize-audit`, `/performance-audit` and `/security-scan-dependencies` now run their audits themselves. For unattended runs, pass the settings as arguments (see Changed); `/swift-preflight --check-only` replaces `swift-release-auditor`. `security-auditor` stays: it's a separate reviewer role with its own instructions that `/security-audit` runs in parallel. Major version bumps: ai-accessibility 1.4.2 → 2.0.0, ai-modernize 1.1.1 → 2.0.0, ai-performance 1.2.2 → 2.0.0, ai-security 2.0.1 → 3.0.0, ai-swift 1.0.2 → 2.0.0.

### Changed

- **Repository and marketplace renamed** — `charlesjones-dev/claude-code-plugins-dev` is now `charlesjones-dev/ai-agent-plugins`, and the marketplace `name` in `.claude-plugin/marketplace.json` changed to match. Install IDs change from `<plugin>@claude-code-plugins-dev` to `<plugin>@ai-agent-plugins`. GitHub redirects the old URLs, so existing installs and links keep working, but Claude Code keeps those installs under the old marketplace name. To switch, remove the old marketplace, add `charlesjones-dev/ai-agent-plugins` and reinstall. Removing the old marketplace uninstalls its plugins. The README has the commands, and a table of renamed commands.
- **ai-seo covers SEO, AEO and GEO** — six skills, all ai-aeo and ai-geo checks and fixes carried over. Major version bump: ai-seo 1.0.1 → 2.0.0.
  - `/seo-audit [seo|aeo|geo|all]` audits one lens or all three (the default, asked first when missing) and takes every setting as an argument, with defaults for unattended runs. It writes one report to `docs/seo-audit/` with a section and a score per lens and no combined score. Findings carry lens-prefixed IDs (`SEO-1`, `AEO-1`, `GEO-1`). The report index gets a column per lens, rows from 1.x are converted, and trends compare against reports in the old `docs/aeo-audit/` and `docs/geo-audit/` folders.
  - `/seo-fix` applies the newest report for every lens it covers, keeps every fix type, confirmation rule and `--dry-run` from the three fix skills, applies fixes two lenses share once, and acts as `--dry-run` in an unattended run. It takes an optional report path, so an older AEO or GEO report can still be applied.
  - `/seo-schema` owns all JSON-LD generation and validation, including FAQPage/QAPage and Organization/Person with `sameAs`. `/seo-schema`, `/seo-fix` and `/seo-faq` share one `json-ld.md` rule set.
  - `/seo-faq`, `/seo-questions` and `/seo-llms-txt` take their setup as arguments and have unattended defaults. With no arguments they behave as before. `/seo-questions` can also start from an earlier question map, including one in the old folder.
- **Audit skills take their settings as arguments** — each asks only for what the arguments leave out, and asks nothing when they cover everything, so the audits can run unattended.
  - `/accessibility-audit [WCAG version] [level] [path or URL]`, such as `/accessibility-audit 2.2 AA src/`. With a URL from the arguments, it uses Playwright visual testing when the Playwright MCP server responds and otherwise audits the HTML and notes that visual testing was skipped. The Playwright setup step now covers Claude Code (`.mcp.json`), Cursor (`.cursor/mcp.json`) and Codex (`codex mcp add`).
  - `/modernize-audit [path] [ai=…] [era=…] [stack=…|auto] [categories=all|…] [severity=all|medium|high] [--defaults]`. `--defaults` asks nothing and uses the defaults for any setting the arguments leave out, which replaces `/modernize-scan`. The same defaults apply when no one can answer, and the report marks each one "(default)". The audit also takes a single file as its scope, and skips categories that can't apply to it. Its category checklist moved to `skills/modernize-audit/references/categories.md`.
  - `/performance-audit [path]` limits the audit to one directory.
  - `/security-scan-dependencies [URL] [frontend|cms|headers|all]`. With only a URL in an unattended run, the scope is `all`. The skill also gained build-tool detection (Webpack, Vite, Turbopack, Parcel), including a warning when a Vite dev server is exposed.
  - Their report paths are repository-relative (`docs/accessibility/`, `docs/modernize/`, `docs/performance/`, `docs/security/`) rather than written with a leading slash.
- **ai-git `/git-commit-push-pr`** — takes `--preflight`, which runs `/git-preflight --fix` first and stops if it applied fixes or problems remain, and `--no-pr`, which stops after the push. It used to ignore all arguments. It reads the default branch from `gh` instead of assuming `main`, returns the URL of a PR that's already open, stops when a push is rejected or `gh` is missing, and writes a test plan with only what was actually run. In Codex and Cursor it runs preflight by loading the `git-preflight` skill.
- **ai-git `/git-preflight`** — moved from ai-workflow, so it now runs in Codex and Cursor too. It no longer depends on Claude Code for platform detection or questions.
- **ai-workflow `/workflow-babysit`** — points to `/install-github-app` instead of `/workflow-claude-actions` when Claude Code review is off, including its "Update workflow file with latest version" option, and treats the summary comment a v2.1.229 or later review workflow posts as a clean pass.
- **ai-security `/security-cvp-audit`** — its ignore rule no longer hides `/security-audit` reports. When git already tracks files in `docs/security/`, it ignores only the audit's own paths (`/docs/security/*cvp*audit*`, `/docs/security/tests/`, `/docs/security/harness/`); otherwise it still adds `/docs/security/` and says that also covers `/security-audit` reports. It no longer suggests `git rm -r --cached docs/security`. Its reports are now named `<date>-security-cvp-audit.md`, so they no longer end in `-security-audit` like `/security-audit`'s. Recon reads only the newest `/security-audit` report pair, and treats `/security-scan-dependencies` reports as leads only.
- **ai-swift** — `/swift-preflight` can't run `/swift-ci-scaffold` or `/swift-verify`, which are command-only, so its fix step now prints which command to run for which findings, with the path and flags filled in, plus a guided list for the edits no command makes. `--fix` prints that list without asking. `/swift-diagnose` and `/swift-ci-scaffold` also name the command to run instead of handing off, and all five skills read arguments in Codex and Cursor too.
- **ai-knowledge stores the knowledge base as Claude Code rules** — instead of a CLAUDE.md table that asked Claude to read each article at the right moment. Scoped articles live in `.claude/rules/kb/` with `paths` frontmatter and load when Claude reads, writes or edits a matching file, and pinned ones load every session. Articles with only keywords live in `.claude/kb/` and are read on demand. The always-loaded `.claude/rules/kb/_index.md` lists every scoped and on-demand article with its keywords, so a 1.x row's keywords still bring in a scoped article by topic, and Claude names each scoped or on-demand article it loads in one line (`📖 Loaded KB: conventions/api.md`). CLAUDE.md gets nothing. In frontmatter, `scope` becomes `paths` and an article's folder replaces `pinned`; the `related` and `sources` fields and `[[wiki-links]]` give way to plain paths in an optional Related section. Teammates get the knowledge base without installing the plugin. `/kb-add [note | path, glob or URL ... | --absorb]`, `/kb-query <question> | search <terms> | tag:<tag> | list`, `/kb-prune [remove <article> | organize]` and `/kb-learn [focus]` take arguments.
- **ai-knowledge `/kb-learn`** — Claude can now run it itself (`auto <learning>`), but only under auto-capture or when you ask it to save something; a user stating a rule isn't enough. Typed as `/kb-learn`, it still reviews the whole conversation and asks before saving.
- **Codex catalog** — Codex now reads `.agents/plugins/marketplace.json` instead of the Claude Code catalog, so it lists only the 8 plugins that run there. Codex users who installed a Claude Code-only plugin from the old catalog no longer get updates for it.
- Every plugin's `repository` field, the README install lines, and the report footers in `/seo-audit`, `/seo-questions` and `/compliance-notice-generate` point at the new URL. The `/seo-audit` reports no longer call the plugin a Claude Code plugin.
- README rewritten with a "Runs in" column, install steps for Claude Code, Codex and Cursor, and a section on moving from `claude-code-plugins-dev` that maps each renamed command. The portable plugins' READMEs add Codex and Cursor install steps and note what works only in Claude Code, such as `claude mcp add`. CONTRIBUTING, SECURITY and CLAUDE.md describe the new files, and CLAUDE.md now says not to write agents that only load a skill, or skills that tell the agent to run a command-only skill.
- Marketplace descriptions: "Plugins for git and project workflows, code audits and release checks. All 13 run in Claude Code, and 8 also run in Codex and Cursor." for Claude Code, and "Plugins for code audits, release checks, git workflows and writing cleanup in Claude Code, Codex and Cursor." for Cursor.

### Added

- **Codex and Cursor support** — ai-accessibility, ai-compliance, ai-git, ai-modernize, ai-performance, ai-seo, ai-slop and ai-swift are listed in two new catalogs, `.agents/plugins/marketplace.json` (Codex) and `.cursor-plugin/marketplace.json` (Cursor). Each has a root `plugin.json` in the [Agent Plugins](https://agent-plugins.org/) 1.0 format next to its `.claude-plugin/plugin.json`. Codex and Cursor read the root manifest first, and Claude Code ignores it. Minor version bumps: ai-compliance 1.0.1 → 1.1.0, ai-slop 1.0.0 → 1.1.0. The other six get major bumps under Removed and Changed.
- **ai-slop `/slop-rewrite`** — rewrites a file, a glob, or a block of text pasted right after the command, so it reads as a person wrote it. Leading `type=` (`docs`, `readme`, `blog`, `pr`) and `level=` (`light`, `standard`, `heavy`) settings skip the matching questions. Pasted text comes back as one block to copy, and files change only after you approve the edits. It reads the project's writing rules first, works from the same `signals.md` as `/slop-audit`, and lists any line that needs a fact it doesn't have as a question instead of inventing one. `signals.md` gains the humanize patterns it lacked: copula avoidance, wordy filler phrases, hedging, unnecessary prefixes, trailing -ing analysis, vague attributions, false ranges, upbeat endings, conclusion signposts, chatbot leftovers, formatting habits and developer-text padding.
- **ai-security `/security-cvp-audit [focus area or path] [--model <audit-model-id>]`** — ai-cvp's sandboxed audit planner. It does read-only recon, then writes a paste-ready audit prompt for a sandboxed session on a stronger model, a launch checklist and a fix prompt. `/security-audit` and `/security-cvp-audit` each name the other.
- **ai-ado `/ado-create [feature|story|task] [parent ID] [title]`** — one command for Features, User Stories and Tasks. It keeps every question, field and rule from the three old skills and asks only for what the arguments leave out. It looks up the parent first and warns when a story's parent isn't a Feature or a task's parent isn't a User Story.
- **ai-knowledge `/kb-migrate [--dry-run] [auto=off] [agents=off]`** — moves a 1.x knowledge base to the new layout. It maps each table row and article to pinned, scoped or on-demand and asks before changing anything, moves files with `git mv` so history follows, rewrites `*.ext` globs as `**/*.ext`, drops scopes that pointed at `docs/kb/` itself (in 2.x they'd load the article with every knowledge base read), keeps every row's keywords in `tags`, turns links into plain paths, and removes the CLAUDE.md Knowledge Base section, the `/kb-auto` block and `docs/kb/.obsidian/`. It's safe to re-run, and on a migrated knowledge base it checks and repairs the format. The other commands stop and point to it while a 1.x knowledge base exists. It also finds notes that still point at renamed or removed marketplace commands, plugins and report folders, such as `/writing-humanize`, `/geo-audit` or `docs/geo-audit/`, in the knowledge base, CLAUDE.md, CLAUDE.local.md, AGENTS.md, other `.claude/rules/` files, `.gitignore` and `docs/`. It works from `command-map.md`, a map of every rename and removal since 1.0. Simple renames are applied with the migration and other changes are proposed as sentence rewrites; files outside the knowledge base change only after a separate yes, and dated notes, logs and changelogs are left alone. Its format check runs the same scan, so running `/kb-migrate` again after a marketplace update catches newly stale references.
- **ai-knowledge auto-capture** — saves team knowledge as it comes up, the way Claude Code's auto memory saves personal notes, so you don't have to run `/kb-learn`. It's set per developer: `/kb-init` and `/kb-migrate` turn it on unless you pass `auto=off`, and it stays off for anyone who hasn't run either. A SessionStart hook in the plugin adds the instruction when the setting is on and the project has a 2.x knowledge base. Claude then saves corrections, stated rules, settled decisions and gotchas, updates an existing article instead of adding a duplicate, skips personal preferences, and picks the load mode. It reports each save in one line, and "undo" reverses it. It works with auto memory off. Running `/kb-init` again keeps an earlier choice, and `/kb-init auto=on|off` switches it. The setting lives in `git config --local ai-knowledge.autoCapture`, or in `.claude/settings.local.json` outside git.
- **ai-knowledge `AGENTS.md` section** — Codex and Cursor read `AGENTS.md`, not `.claude/rules/`, so `/kb-init` and `/kb-migrate` add a short section between `<!-- ai-knowledge:start -->` and `<!-- ai-knowledge:end -->` markers, creating the file if needed. It tells those agents to read `_index.md` and the pinned articles at the start of a task, the scoped articles whose `paths` match a file before touching it, and an on-demand article when a task matches its index line. Running `/kb-init` again refreshes it, `/kb-migrate`'s format check repairs it, and `agents=off` skips or removes it. It changes nothing in Claude Code.
- **`scripts/check-manifests.py`** — checks that the three catalogs, both manifest formats and the Codex policy files agree, that each skill's `name` matches its folder, that reference files copied between skills are identical (ai-slop's `signals.md`, ai-seo's `json-ld.md` and report index template, and ai-knowledge's `kb-format.md`), and that every plugin command in ai-knowledge's command map exists. Standard library only.
- Install lines in the ai-modernize and ai-knowledge READMEs, which had none.

### Fixed

- **Codex could start command-only skills unprompted** — Codex ignores Claude Code's `disable-model-invocation: true`, so when a prompt matched, it could run any skill that's meant to run only when called, such as `/git-commit-push-pr`. Each of those skills (37 after this release) now has `agents/openai.yaml` with `allow_implicit_invocation: false`, which keeps it out of the skill list Codex gives the model until you pick it. Cursor and Claude Code already honored the frontmatter field. ai-statusline gets only this fix and the new URL: 1.5.0 → 1.5.1. Codex doesn't list the Claude Code-only plugins, but they get the file too, so the check script applies one rule to every command-only skill.
- **ai-ado `/ado-init`** — it told users, and wrote into CLAUDE.md, that the `ado-work-items` skill loads automatically with the Azure DevOps MCP tools. It couldn't: the skill was command-only. The CLAUDE.md section now has four short work item rules (State "New" and unassigned, the parent hierarchy, HTML fields, Story Points and hours) and points to `/ado-create`. Running `/ado-init` on a project whose section mentions `ado-work-items` replaces that paragraph and leaves the settings alone.
- **ai-ado config reading** — `/ado-init` has written a line-per-value format since 1.1, but the create skills and `/ado-log-story-work` read only the 1.0 format, and `/ado-timesheet-report` read only the newer one. `/ado-create`, `/ado-log-story-work` and `/ado-timesheet-report` now accept either.
- **ai-git `/git-commit-push-pr`** — the PR footer now names the agent that ran the skill instead of always crediting Claude Code. Commits carry no AI attribution in any agent.
- **ai-git `/git-preflight`** — no longer pauses at "Ready to run checks?", no longer offers tool setup with `--fix` or `--check-only`, and its two check-order lists now agree.
- **ai-knowledge 1.x links** — 1.x wrote `related: [[a]], [[b]]`, which isn't valid YAML, and Claude Code doesn't load a rule whose frontmatter won't parse. `/kb-migrate` drops the `related` and `sources` fields and turns their links, and any `[[name]]` links in article bodies, into plain paths.
- **ai-security `/security-cvp-audit`** — the output contract check skips `/security-audit` and `/security-scan-dependencies` reports, and the fix prompt moves only a report file the check printed and checks staged files instead of `git status` before committing.
- **ai-seo** — the SEO lens no longer suggests HowTo or FAQ markup for rich results, and `/seo-llms-txt` no longer saves validation output next to `llms.txt` in the public folder, where the site would publish it.
- **ai-swift `/swift-verify`** pointed at ai-workflow's `/workflow-preflight`. It now points at ai-git's `/git-preflight`.
- Marketplace metadata version bumped `2.12.0` → `3.0.0`. The major bump is for the changed install IDs, the merged plugins and the removed skills and subagents.

## [2.12.0] - 2026-10-10

### Added

#### AI-Workflow Plugin (v2.0.1 → v2.1.0)

- **`/workflow-babysit`** — takes the current branch to production in one unattended run. Runs from `/workflow-babysit` or when you say "babysit this to prod", and invoking it is the approval to merge.
  - Opens the PR itself when there isn't one: commits uncommitted changes in the repo's style, branches off the default or staging branch, pushes, and targets staging when the repo has a staging flow. It doesn't need `/workflow-ship` first.
  - Asks every question at the start (which uncommitted files to leave out if some look unrelated, what to do when the Claude Code review action isn't set up, and whether to promote other people's unreleased commits already on staging, read from GitHub logins), and warns when a branch rule needs a human approval. Then it runs without stopping. It stops only for a blocking finding still open after 3 rounds, a teammate requesting changes, CI it can't fix, a merge GitHub refuses, or a failed deploy or health check. Every wait has a deadline. Running it again after a stop picks up the open PR, or the release step when run from staging.
  - Waits for CI, the Claude Code GitHub Action, Codex Code Review and Cursor Bugbot on the head commit. Claude Code counts as on only when a workflow running `anthropics/claude-code-action` on pull requests is on the default branch and enabled, has its secret set, and posts its findings to the PR. A workflow that runs `/code-review` without `--comment` or another way to comment would otherwise pass as a clean review. A run whose log says `Skipping action due to workflow validation` counts as no review. A clean Codex pass that posts only a 👍 reaction counts as done. Each reviewer has a time limit.
  - Fixes correctness, data-loss, security and regression findings in code the PR changed, opens issues for the rest or replies "by design", and resolves every bot thread. Claude Code re-reviews by itself after each push and Codex gets one scoped `@codex review` per round, with 3 rounds of fixes at most. A finding Claude Code raises again after it was answered gets a link to the earlier reply instead of a second round. When the review workflow doesn't run on pushes, the local `/code-review` covers the new commits. It never resolves a person's thread or merges over a requested change. A repo's CLAUDE.md can set its own triage rules.
  - **Cursor Bugbot** — detected by its `Cursor Bugbot` check run. A pass is done when a `<!-- BUGBOT_REVIEW -->` review names the head commit, and reviews marked `BUGBOT_REVIEW_STALE` are ignored. Only `cursor[bot]` comments with a `BUGBOT_BUG_ID` count as findings, so Cursor Automations approvals and Autofix results aren't triaged. Findings are handled High Severity first, and every location listed under "Additional Locations" is checked. Bugbot re-reviews by itself on pushes; when it doesn't run on the new commit within 5 minutes, the skill posts one `bugbot run`. It also posts one after resolving findings when a required Bugbot check failed on unresolved issues. It never writes `@cursor`, because a mention starts a Cursor agent that can push to the branch.
  - **Bugbot Autofix** — when Autofix commits to the PR branch, the skill waits for the `Cursor Bugbot Autofix` check, pulls its commits, fixes only what it left, and runs `git pull --rebase` before every push. When Autofix makes a separate branch, the skill fixes the finding in the PR and doesn't merge that branch.
  - When the Claude Code action isn't set up, it can run the built-in `/code-review` locally on each PR in its place and post the findings and what happened to them as a PR comment.
  - Merges only the commit that passed the review gate (`--match-head-commit`), never with `--admin`, and uses a merge commit for release PRs so staging and the default branch don't diverge. Each PR's own base decides whether it goes on to the release step. If GitHub's automatic branch deletion removes staging when the release PR merges, it recreates staging at the same commit.
  - With a staging flow, it watches the staging deploy before promoting, opens or reuses a `Release:` PR, and reviews it the same way.
  - Watches the production deploy without deploying anything itself: GitHub deployments first (Vercel, Railway and other hosts that report to GitHub), then GitHub Actions deploy runs, then a linked host CLI. Railway gets per-service status, logs and domains through its CLI, since Railway reports one GitHub deployment per environment. The health check skips `environment_url` values that point at a host dashboard, and treats a 401 or 403 from a protected URL as inconclusive.
  - Follows deploy rules from CLAUDE.md, such as starting staging services before a staging deploy.
- **`/workflow-claude-actions`** — sets up or updates the Claude Code GitHub Actions so PR reviews post inline comments and both workflows run on the newest Opus. Builds on the built-in `/install-github-app`.
  - Passes `--model opus` on the review and `@claude` mention workflows. The alias follows the newest Opus the action's bundled Claude Code knows about, and the floating `@v1` tag picks up new releases without edits. It asks before moving a pinned action to `@v1` or replacing a different model.
  - Edits existing workflows in place: adds the model, `--comment` on the `code-review` prompt and the inline-comment tool, and keeps triggers, filters, permissions and auth. Workflows from older versions of `/install-github-app` ran `/code-review` with no way to post, so their findings never reached the PR. For pre-v1 workflows it recommends regenerating them with `/install-github-app` first.
  - Copies the bundled workflows when one is missing, with a subscription token (`CLAUDE_CODE_OAUTH_TOKEN`) or an Anthropic API key (`ANTHROPIC_API_KEY`). For a missing workflow next to one on Bedrock, Vertex, Foundry or workload identity federation, it copies that workflow's whole auth setup. The bundled review workflow skips fork PRs and bot PRs, which get no OIDC token or are refused by the action. On public repos the skill offers to add that guard to an existing review workflow.
  - Checks for the secret on the repo and the organization, and gives you the commands to set a missing one in your own terminal. It never asks for, prints or passes a token.
  - Checks `ANTHROPIC_MODEL`, which overrides `--model`, and edits every action step in a workflow. It adds the inline-comment tool without quotes so a double-quoted `claude_args` stays valid, and parses every edited file as YAML before showing the diff.
  - Skips asking about the Claude GitHub App when `claude[bot]` has commented in the repo recently. It commits, pushes and opens one PR only after you approve the diff, targets staging when work lands there, switches back to your branch whenever it stops, and never merges or changes repo settings.
  - Explains why the PR's own review check passes without reviewing (and, in staging repos, why reviews pause on staging PRs until promotion), why `pull-requests: read` findings from bot reviewers are false positives, and how to confirm the model from the run log.
- `/workflow-babysit` points to `/workflow-claude-actions` when Claude Code review is off or its review workflow can't post to the PR.

### Fixed

#### AI-Workflow Plugin (v2.0.1 → v2.1.0)

- **`/workflow-ship` preflight step** — `/workflow-preflight` had `disable-model-invocation: true`, so Claude Code refused the Skill tool call that `/workflow-ship` makes in its first step and told Claude not to run the checks another way. `/workflow-preflight` can now be invoked by Claude, and `/workflow-ship` passes `--fix` so preflight applies auto-fixes without stopping at its numbered menu. Claude can also run preflight when you ask to check code before committing.
- Marketplace metadata version bumped `2.11.3` → `2.12.0`.

## [2.11.3] - 2026-10-09

### Fixed

#### AI-CVP Plugin (v1.0.2 → v1.0.3)

- **Audit prompt output contract** — an audit whose sandbox blocked the repo's own test harness invented its own layout: a misnamed report, different finding IDs, no test-path column, and live source files outside `docs/security/tests/`. The final `git status` check passed because git ignores `docs/security/`, and the fix prompt pointed at files that didn't exist. The archive rule was a step ("once it has run, move it"), so it never fired when no test ran in the source tree. The prompt now ends with one output contract that describes the end state:
  - the report at exactly the prompt's path, even if the audit runs on a later date, with `CVP-NN` IDs and each test's archived path in the summary table;
  - every proof test, helper and fixture at `docs/security/tests/<path it would run from>.disabled`, whether or not it ever sat in the source tree;
  - alternative-harness scripts and run logs in `docs/security/harness/`, with no extension the repo's compiler, test runner, formatter or linter picks up, since most of those tools don't read git's ignore rules;
  - build staging in a `mktemp -d` folder outside the repo.
- **Contract check** — before finishing, the audit model runs `find docs/security -type f ! -path '<report>' ! -path 'docs/security/tests/*.disabled' ! -path 'docs/security/harness/*'`, which should print nothing, and `git status --porcelain`. When `docs/security/` already holds earlier reports, the check adds `-newermt` with the planning time so it lists only the audit's files, and the contract says to leave earlier files alone.
- **Alternative harness** — when the sandbox blocks the repo's test command, the audit model may build its own harness under the contract. A result counts as Confirmed only if the test would also compile and run unchanged in the real project, and the report gives the command that runs each such test there.
- **Fix prompt** — step 1 no longer assumes the contract held. It runs the same check, moves the newest `.md` directly under `docs/security/` to the expected report path if the report isn't there, moves misplaced tests into `docs/security/tests/<path>.disabled` (including tests stored relative to a test target's folder), disables source-extension files in `docs/security/harness/`, tells you what moved, reruns the check, and then uses the report's own IDs. Step 2 runs every test the sandbox kept from running through the real project, checks that each one actually ran, and tries to settle Unconfirmed findings with local tests, never real servers. When the project file lists sources explicitly (XcodeGen, or an Xcode project without synchronized folders), it regenerates or updates the project whenever a test moves in or out.
- **Apple apps** — recon now warns that the strict sandbox can block `xcodegen` and `xcodebuild` entirely, not just the test run: Foundation writes temp files under `getconf DARWIN_USER_TEMP_DIR` rather than `$TMPDIR`, and the sandbox denies writes there. For apps whose only harness is `xcodebuild`, the checklist offers an optional launch line that adds that folder to `sandbox.filesystem.allowWrite`. Tested on an XcodeGen iOS app under Claude Code 2.1.295 and Xcode 27: with the line, `xcodegen generate` and `xcodebuild build-for-testing` (DerivedData under `$TMPDIR`, `-disable-sandbox` for macro plugins) succeed in the sandbox. `xcodebuild test` still fails on iOS and macOS, because the simulator and `testmanagerd` are out of reach, so tests run through an alternative harness and the fix session reruns them.
- **Project MCP servers** — recon checks `.mcp.json` and `.claude/settings*.json` for servers that start without a prompt (`enableAllProjectMcpServers`, `enabledMcpjsonServers`). MCP tools run outside the sandbox, so the reply warns about them, the checklist says to disable them with `/mcp` before pasting the prompt, and the audit prompt tells the audit model not to call MCP tools.
- **Launch checklist** — the final step runs the contract check as well as `git status`; anything either prints is normalized by the fix prompt's first step.
- Marketplace metadata version bumped `2.11.2` → `2.11.3`.

## [2.11.2] - 2026-10-07

### Added

#### AI-Statusline Plugin (v1.4.1 → v1.5.0)

- **Sandbox indicator** — the Bash script template can show `Sandbox` in orange right after the effort level while Claude Code's Bash sandbox is on for the session, and hides it while the sandbox is off. New `SHOW_SANDBOX` toggle (default **off**). Existing status lines don't change; to add it, re-run `/statusline-wizard` and select it.
  - The status line payload has no sandbox field, so the script resolves `sandbox.enabled` the way Claude Code does, taking the first layer that sets it: managed settings (`managed-settings.json` and `managed-settings.d/`), `--settings` on the `claude` command line (inline JSON or a file path, read from the process found through `$CLAUDE_PID` or by walking up the process tree), `.claude/settings.local.json` at the repository root (the main checkout's root in a worktree) and then in the starting directory, `.claude/settings.json`, and the user's `settings.json` (respecting `CLAUDE_CONFIG_DIR`). A `/sandbox` change shows up on the next refresh.
  - On Linux and WSL2 the indicator stays hidden when `bwrap` or `socat` is missing, since the sandbox can't start without them. It can't read MDM profiles or server-managed settings, and the docs say to confirm with the `touch ~/sandbox-probe` check when it matters.
  - Native Windows has no sandbox, so the PowerShell template has no indicator, and both wizards leave the option out on Windows.
- `/statusline-wizard` and `/statusline-edit` — "Sandbox indicator" is a new option in the Project Display question. `/statusline-edit` leaves it out for scripts generated before 1.5.0 and points to `/statusline-wizard`.

### Changed

#### AI-CVP Plugin (v1.0.1 → v1.0.2)

- **Launch checklist** — the audit session now starts with one command instead of the `/sandbox` panel and Shift+Tab: `claude --model <audit-model-id> --permission-mode auto --settings '{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false,"failIfUnavailable":true}}'`.
  - The settings last one session and write nothing to `.claude/settings.local.json`.
  - Strict mode set through `--settings` makes the sandbox admin-required, so on Claude Code v2.1.285 or later the audited repo's own `.claude/settings.json` and `.claude/settings.local.json` can't loosen it (their `excludedCommands`, `allowWrite` and `allowedDomains` entries are ignored). The README's requirements now list v2.1.285.
  - `failIfUnavailable` makes Claude Code exit at startup instead of running commands unsandboxed when the sandbox can't start.
  - The checklist checks `/status` for `Command line arguments` instead of opening `/sandbox`, which can't change settings that come from the command line.
- **Shorter reply** — `/cvp-defense-audit` no longer prints the audit prompt in the conversation. The reply gives the path to each prompt, whether the audit prompt is on the clipboard, whether the ignore rule was added, an audit checklist, a fix checklist and the warnings. The fix checklist covers phase 3: quit the audit session, start `claude --model opus` unsandboxed, copy the fix prompt with the same clipboard tool, and paste it. Without a clipboard tool, both checklists say to open the file and copy it, replacing the `/copy` fallback, which needed the prompt in the conversation.
- Marketplace metadata version bumped `2.11.1` → `2.11.2`.

## [2.11.1] - 2026-10-07

### Fixed

#### AI-CVP Plugin (v1.0.0 → v1.0.1)

- **`/cvp-defense-audit` audit prompt** — the audit session no longer leaves failing proof tests across the source tree, where a commit would turn CI red. It still writes each test where the repo keeps its tests and runs it, then moves it to `docs/security/tests/` under the same repo-relative path with `.disabled` appended (for example `docs/security/tests/src/auth/session.cvp.test.ts.disabled`). Before finishing, it checks `git status` for strays. The report now always goes to `docs/security/<date>-cvp-security-audit.md`, and the summary table lists each finding's archived test.
- **`/cvp-defense-audit` ignore rule** — the planning session now adds `/docs/security/` to `.git/info/exclude` unless git already ignores it, so the report and archived tests stay out of commits in open-source repos and repos with confidential findings. The exclude file is never committed, so the repo carries no hint of the folder, and it applies to every worktree of the clone. The warnings list any files git already tracks under `docs/security/`. The rule also covers ai-security's reports in the same folder.
- **Launch checklist** — drops the `security/cvp-audit-<date>` branch, which would now hold nothing. Instead it asks for a clean `git status` before launch and adds a final `git status` check that should come back empty.
- **Fix prompt** — checks that `docs/security/` is ignored (adding the exclude line if it isn't) and archives any stray proof tests. It runs each proof from a temporary copy, and restores the proof test with `mv` (dropping `.disabled`, which removes the archived copy) on the fix branch. It never commits anything under `docs/security/`.
- Marketplace metadata version bumped `2.11.0` → `2.11.1`.

## [2.11.0] - 2026-10-07

### Added

#### AI-CVP Plugin (new — v1.0.0)

New plugin for planning a defensive security audit of code you own or are authorized to test. The audit itself runs in a strict sandbox on the strongest security-capable model you can use.

- `/cvp-defense-audit` — phase 1 of a three-phase audit. The planning session does read-only recon and writes a paste-ready audit prompt, a sandbox launch checklist and a fix prompt. The audit session (auto mode, `/sandbox` in strict mode) maps the attack surface, writes one failing test per finding as proof, and writes a report without fixing anything. The fixing session verifies each proof and ships each fix with its proof test as the regression test.
  - Asks what authorizes the audit (Cyber Verification Program enrollment, ownership or maintenance, or authorized third-party testing) and writes only that into the prompt. It never claims enrollment by default, and stops if there's no authorization.
  - Recon covers entry points, auth and tenancy, untrusted-input sinks, billing, secrets (names only), integrations, CI and supply chain, deploy config, the test harness and earlier audits. With `gh` signed in, it adds open Dependabot and code-scanning alerts and notes when either feature is disabled.
  - Picks 5 to 9 attacker goals from `attack-catalog.md` (web apps and APIs, Apple apps, libraries, CLIs and Claude Code plugins, Home Assistant integrations, static sites) and rewrites each in the repo's own actors, assets and files.
  - The prompt names the test framework, a file name with a `cvp` marker (`*.cvp.test.ts`, `test_cvp_*.py`) placed by the repo's convention, an existing test whose mocking to copy, libraries to mock because they call the network during verification, the single-file run command for each package, and a report path that matches the repo's audit naming. Recon also flags stale workspace builds and tests that bind localhost ports.
  - `fix-prompt-template.md` drives phase 3: re-run each proof outside the sandbox, propose checks for what code couldn't settle, triage, fix only what you pick on branches from the integration branch, never merge the audit branch, and update the report's status for each finding.
  - Saves both prompts to `~/.claude/cvp-audit-prompts/`, copies the audit prompt to the clipboard (`pbcopy`, `wl-copy`, `xclip` or `clip.exe`), and warns that the files map the attack surface and shouldn't be committed or posted.
  - Model-agnostic: `--model <audit-model-id>` fills in the launch line, and the skill refers to the planning, audit and fixing models by tier rather than by name.
- Marketplace metadata version bumped `2.10.0` → `2.11.0` (new plugin).

### Changed

- **CONTRIBUTING.md** — test a fix by loading the plugin from your clone with `claude --plugin-dir`, instead of adding the clone as a local marketplace. The flag needs no install, and for that session it replaces an installed copy of the same plugin.

## [2.10.0] - 2026-10-06

AEO and GEO are now separate plugins. AEO (Answer Engine Optimization) is about being *the* direct answer in a featured snippet, voice reply or answer box. GEO (Generative Engine Optimization) is about being cited and mentioned inside AI answers that draw on many sources. ai-geo's direct-answer checks moved to the new ai-aeo plugin, and both plugins were checked against vendor documentation current as of October 2026.

### Added

#### AI-AEO Plugin (new — v1.0.0)

- `/aeo-audit` — scores how ready answer pages are to be lifted as the direct answer, across nine weighted categories: answer-first formatting, question headings, concise definitions, real lists and tables, snippet eligibility controls, FAQ sections and structured data, voice and assistant readiness, answer trust signals, and technical accessibility. Writes timestamped reports to `docs/aeo-audit/` with a `README.md` index (trend indicators 📈 📉 ➡️), `latest.md` and an optional `.gitignore` entry, the same way `/geo-audit` does.
  - Searches every source of `noindex`, `nosnippet`, `max-snippet`, `data-nosnippet` and Bing `nocache` / `noarchive`: meta tags, framework metadata APIs, header config, middleware and robots.txt. Lists the Search Console "Search generative AI" setting as a manual check.
  - Flags accordions that render answers only after a click (`{open && …}`, `v-if`, `{#if}`), main answers collapsed by default, and lists or tables drawn with divs.
  - Optional live URL check: fetches up to ten deployed pages to confirm answers are in the served HTML and to read the robots directives actually sent.
- `/aeo-fix` — applies fixes from the latest audit: safe fixes as one batch, a keep/remove/narrow question for every snippet control, answer-first rewrites and question headings drawn only from the page's own text, and refactors for click-to-load accordions and CSS-grid tables. Supports `--dry-run`.
- `/aeo-questions` — builds a question map from the site's own headings plus typed questions, a Search Console or Bing Webmaster Tools export, or web search suggestions (each linked to its source). Merges duplicates, assigns one owner page per question, and marks each answered first, buried, partial, missing or competing. `/aeo-audit` scores question coverage against the latest map.
- `/aeo-faq` — builds, updates or validates visible FAQ sections, with optional FAQPage or QAPage JSON-LD rendered from the same data. Drafts answers only from site content or the user, and keeps the main answers open.
- Marketplace metadata version bumped `2.9.0` → `2.10.0` (new plugin).

### Changed

#### AI-GEO Plugin (v1.1.1 → v1.2.0)

- **`/geo-audit` categories rebuilt around GEO** — AI Crawler Access, Technical AI Accessibility, Topical Authority (new), Original Research & Evidence (new), Expert Perspectives & Authorship, External Validation (new), Entity Clarity, Extractable Passages, Content Freshness, and llms.txt & Markdown Access. FAQPage, speakable, question headings, definitional openings and conversational heading checks moved to `/aeo-audit`. Scores aren't comparable with earlier audits; the index marks the first 1.2.0 run with 🔄 instead of a trend.
- **Three bot groups instead of two** — training crawlers, AI search indexers and user-triggered fetchers, plus Googlebot, Bingbot and Applebot. Adds AI search indexers from more vendors (Meta-WebIndexer, Amzn-SearchBot, MistralAI-Index, DuckAssistBot) and more user fetchers (meta-externalfetcher, Amzn-User, MistralAI-User, Google-Agent), and notes which fetchers say robots.txt may not apply to them.
- **Optional live URL check and web search** — `/geo-audit` can compare the deployed robots.txt with the repo (CDNs such as Cloudflare can add rules), confirm content is in the served HTML, and test responses to AI user agents. With web search it adds a dated off-site snapshot of brand mentions and reviews, which isn't scored.
- **Measuring citations** section in the report: Bing Webmaster Tools AI Performance, Search Console's Generative AI performance report, server logs and a fixed question panel.
- `/geo-fix` asks three separate robots.txt questions, offers to swap retired bot names for current ones, hands snippet controls to `/aeo-fix`, asks for sources behind unsourced statistics, scaffolds author pages and topic hubs, and prints off-site work as manual steps.
- `/geo-llms-txt` and the README now state that Google Search ignores `llms.txt`, that some coding tools read it, and that Lighthouse's agentic browsing audit checks for it. Markdown companion routes are optional and recommended only for developer docs.

### Fixed

- **ai-geo** — `/geo-audit` listed Google-Extended in its citation crawler table. It's a robots.txt token, not a crawler, and covers Gemini training and grounding in Gemini Apps and Vertex AI only. It doesn't affect Google Search, so it can't remove a site from AI Overviews or AI Mode; those follow `nosnippet`, `max-snippet`, `data-nosnippet`, `noindex` and the Search Console "Search generative AI" setting.
- **ai-geo** — a missing `llms.txt` could be rated Critical and the category carried 15% of the score. It's now Low (Medium for developer docs) at 5%, since Google says Google Search ignores the file and no AI search provider has said it uses it.
- **ai-geo** — removed claims that FAQPage and HowTo "are disproportionately cited by AI engines", that AI engines "prefer markdown", and that Markdown companions are "the single biggest citation-quality improvement". None has a primary source. Google stopped showing HowTo rich results in 2023 and FAQ rich results in May 2026.
- **ai-geo** — `Dataset` markup is described as used by Google Dataset Search rather than Search, and ClaimReview as being phased out of Google Search.
- **ai-geo** — FacebookBot and Omgilibot were dropped from the bot tables (Meta no longer documents FacebookBot; Omgilibot has no vendor documentation), and bot documentation links point to current pages (OpenAI's moved to developers.openai.com, Anthropic's to support.claude.com).
- **ai-geo** — skill examples quoted the owner's own sites and name; they now use generic examples.
- **ai-geo** — `/geo-llms-txt` asked a site-type question with six options (AskUserQuestion allows four) and offered `llms-full.txt` as an alternative to generating `llms.txt`. It now asks mode, full-text companion and site type as separate questions.
- **ai-geo** — JSON-LD examples escape `<` so text in the data can't close the script tag.

## [2.9.0] - 2026-10-06

### Added

#### AI-Slop Plugin (new — v1.0.0)

New plugin for auditing what a codebase shows its users: copy that reads as AI-written, layouts that read as templates, metadata built from boilerplate, and factual errors in all of them.

- `/slop-audit` — report-only audit of every user-facing surface: pages and shared layout, data files that feed cards, forms, emails, visible error text, legal pages, meta and OG tags, JSON-LD, `llms.txt`, app strings and store metadata, README and `--help` text.
  - Reads the project's voice rules, documented house style and earlier audit decisions first, so deliberate choices aren't flagged and settled questions aren't asked again.
  - Counts habits that repeat across the site (em dashes, the main tagline, triplets, "X, not Y" slogans, a word the copy leans on) and how many files each appears in.
  - Checks facts: legal pages against the third parties the code loads (and the live page's scripts when given a URL), figures and names that differ between pages, claims another page contradicts, and links or components that lead nowhere.
  - Scores each area 0–100, quotes every finding with `file:line` and a concrete fix, then ends with a fix plan, its defaults and numbered questions. Edits start only after you answer; it then removes old wording from every metadata surface, runs the project's checks, and records your answers as project rules.
  - Ships its checklist as `signals.md`: sentence, structure, claims, positioning, visual and metadata tells, plus a list of things not to flag.
- Marketplace metadata version bumped `2.8.1` → `2.9.0` (new plugin).

### Changed

- **Docs rewrite after an AI slop audit (October 2026)** — root README, CONTRIBUTING.md, SECURITY.md, every plugin README, all 15 marketplace and `plugin.json` descriptions, and several skill and agent descriptions.
  - Plugin descriptions now open with what the plugin does. "AI-powered" and the "Noun - Clause" shape are gone.
  - Removed emoji headings, "Built with ❤️" closers, "Time Savings" sections with estimated hours, and unmeasured percentages.
  - Cut repeated lists and IS / IS NOT blocks. Plugin READMEs are shorter, with a short "Limits" section where one is needed.
  - The GitHub repository description now matches the README tagline.
- **CONTRIBUTING.md** — covers bug reports and fix PRs only (new plugins and features start as an issue), and describes the current `skills/` and `agents/` layout instead of the removed `commands/` folder and `/plugins-scaffold`.
- **SECURITY.md** — only the latest marketplace release gets security fixes. Reports go through the contact form, with a reply within one business day.
- **CLAUDE.md** — new Documentation Style rules that record these decisions.
- Patch releases for the docs and fixes below: ai-accessibility 1.4.2, ai-ado 1.3.3, ai-compliance 1.0.1, ai-geo 1.1.1, ai-git 1.3.2, ai-knowledge 1.5.2, ai-modernize 1.1.1, ai-performance 1.2.2, ai-security 2.0.1, ai-seo 1.0.1, ai-statusline 1.4.1, ai-swift 1.0.2, ai-workflow 2.0.1, ai-writing 1.0.1. Every `plugin.json` keyword list now matches its `marketplace.json` entry.

### Fixed

- **ai-accessibility** — WCAG criteria counts in the README and in `/accessibility-audit` reports were WCAG 2.0's numbers. They now give 78 criteria for 2.1 and 86 for 2.2, with per-level counts. The touch-target rule is 24×24px at AA (SC 2.5.8) and 44×44px at AAA (SC 2.5.5), and focus-indicator contrast cites SC 1.4.11. The README now lists the 508 / WCAG 2.0 AA option and has a Plugin Details section.
- **ai-geo** — `/geo-fix` and the README used `anthropic-ai` and `Claude-Web`, which Anthropic doesn't document. They now use ClaudeBot, Claude-User and Claude-SearchBot. Google-Extended is described as a robots.txt control token, and "SearchGPT" is now ChatGPT search. `/geo-llms-txt` no longer calls the blockquote required (the llms.txt spec requires only the H1). The README documents `--dry-run` and the v1.1.0 discoverability checks.
- **ai-knowledge** — the auto memory comparison now matches the Claude Code docs: a `MEMORY.md` index plus topic files, the first 200 lines loaded at session start, and `/memory` for browsing.
- **ai-modernize** — removed "Claude Sonnet 2" (no such model) from the README and `/modernize-audit`, and dropped stale model names from its time estimates. The README's stack list names only stacks the skill checks.
- **ai-seo** — `nuxt-simple-sitemap` is now `@nuxtjs/sitemap`, TanStack Start's head component is `<HeadContent />`, and a dead web.dev link is gone.
- **ai-writing** — `/writing-humanize` counts 26 patterns, not 24, and its before/after example no longer invents a citation.
- **ai-git** — the README no longer says the plugin has agents or that `/git-commit-push` stages all changes. It stages the changed files by name and skips secrets.
- **ai-ado** — `/ado-init` had lost its README heading and was described as writing work item guidelines. The timesheet example totals now add up, and the roadmap of unbuilt skills is gone.
- **ai-performance** — the README no longer promises custom analysis templates or CI/CD gates.
- **ai-statusline** — "three categories" of display options is now four, and the examples use a current model label.
- **ai-swift** — removed unverified figures from the README and `/swift-preflight`.
- **ai-workflow** — added the missing `/workflow-ship` section and removed unbacked "syncs via /plugin update" claims. The README's check order matches what `/workflow-preflight` runs, and its `argument-hint` is quoted so YAML reads it as a string.
- **ai-compliance** — Apache 2.0's NOTICE requirement applies only when the project ships a NOTICE file, and BSD licenses use their SPDX names.

## [2.8.1] - 2026-09-10

### Added

#### AI-Statusline Plugin (v1.3.0 → v1.4.0)

- **Monthly spend budget segment** — both script templates (Bash and PowerShell) can now display month-to-date spend across all Claude Code sessions on this machine, e.g. `mo:$47.20/$2000 2.4%`, colored on the same thresholds as the rate-limit segment (green < 50%, yellow < 80%, red above). New `SHOW_SPEND_BUDGET` toggle (default **off**), `SPEND_LIMIT_USD` cap (default `0` = no cap, bare total), and `SPEND_RESET_DAY` / `SPEND_RESET_TIME` (default 1st of the month at 00:00 UTC, matching the Anthropic console) that control when the total rolls over. Existing status lines are unchanged after upgrading.
  - Built for Enterprise seats and API-billed accounts on a monthly spend cap: the host omits `rate_limits` entirely for those accounts, so the 5h/7d segment has nothing to show.
  - The host only reports the current session's `cost.total_cost_usd`, so each render records it to `~/.claude/statusline-spend/<period-start>/<session_id>` (one file per session so concurrent sessions never contend) and the segment sums the current billing period's files. Older period directories are pruned automatically.
  - All filesystem access is guarded: a read-only or missing home directory degrades to showing the current session's cost instead of breaking the status line.
  - Caveats documented where users will see them: counts only sessions rendered after install (no backfill), counts only this machine (not claude.ai web/desktop), and is Claude Code's local estimate, which will not match the Anthropic console.
- `/statusline-wizard` and `/statusline-edit` — rate limits and the new monthly spend budget now live in their own "Usage Limits" question (AskUserQuestion allows at most 4 options per question). Selecting the spend budget prompts for the monthly cap in USD and for when the cap resets (the wizard converts the console's local-time reset into UTC). The rate-limit option's description now explains that the segment is hidden on accounts without rolling windows.

### Changed

- **ai-statusline** script templates — the context percentage now prefers the host-provided `context_window.used_percentage` (newer Claude Code versions) and falls back to computing it from `current_usage` for older versions.
- **ai-statusline** docs — the rate-limit segment's silent absence on Enterprise/API spend-cap seats is now called out in the wizard's Important Notes, the plugin README, and the wizard option description, pointing those users at `SHOW_SPEND_BUDGET`.

## [2.8.0] - 2026-09-05

### Changed

#### AI-Security Plugin (v1.5.1 → v2.0.0) — upgrade notes

- **New report format:** Audits now save a readable Markdown report and a matching JSON file for scripts and automation. Tools that read the old report layout need updating; see the [report format guide](plugins/ai-security/skills/security-audit/references/artifacts.md). Previous reports can still be used for comparisons.
- **Scheduled audits:** Use `/ai-security:security-audit` for a full audit. The `security-auditor` helper now reviews assigned parts using the active model, without restarting the entire audit process.
- Audits respect the folders and exclusions you request. Missing Claude Code file-access settings no longer block an audit or count as an application security problem.
- **Clearer completion status:** The default audit reviews repository code with practical local checks; it does not require access to production or vendor dashboards. A finished review can still flag questions for follow-up. Unread code and other unfinished review work remain partial. New JSON reports use format 1.1; older 1.0 reports retain their original status rules.
- Shortened the plugin README and added plain-language command descriptions and examples.

### Added

- **Clearer evidence:** Reports record what was checked, what supports each suspected problem, and why a concern was confirmed or dismissed. Uncertain concerns and optional improvements are kept separate from confirmed problems.
- **More consistent checks:** Reviews use OWASP ASVS 5.0.0, an application security checklist, alongside checks specific to your project. Reports explain how serious each problem is and how urgently it should be addressed.
- **Comparisons with previous audits:** Reports explain whether earlier findings remain, were fixed, were dismissed, were combined, or still need review. Finding IDs stay the same when their importance changes.
- **Report checking:** A Python tool catches missing information and inconsistent records before formatting the report. Unfinished audits can still produce useful reports clearly labeled partial.

### Fixed

- Audit reports now open with a summary and table of contents, followed by findings and next steps. Full evidence stays in the matching JSON instead of filling the Markdown with thousands of checklist entries; a full technical export remains available on request.
- Audits use at most two reviewers at a time by default and explicitly finish or stop their workers. Completed agents should no longer be left waiting or restarted by courtesy messages.
- Audits must finish available, authorized checks before handing back a report. Unfinished reports explain actual blockers or reached limits; saving a valid report is no longer a stopping point while useful checks remain.
- Removed unsupported security scores and claims that a percentage of the application meets security standards.
- Removed an incomplete example for preventing **server-side request forgery (SSRF)**, where an attacker tricks an application into making requests to unintended destinations. Guidance now covers checking the actual destination, including redirects.
- Suggested fixes are labeled as proposals until applied and tested; optional precautions are no longer automatically counted as security flaws.

## [2.7.1] - 2026-07-15

### Added

#### AI-Statusline Plugin (v1.2.4 → v1.3.0)

- **Effort level segment** — both script templates (Bash and PowerShell) now display the session's reasoning effort level, read from the status line payload's `.effort.level` field. New `SHOW_EFFORT` toggle (default on) and a new "Effort level" option in the `/statusline-wizard` and `/statusline-edit` wizards.
  - Colors match the `/effort` picker: yellow (low), green (medium), light purple (high), dark purple (xhigh), per-character rainbow (max), and a purple-explosion `✦ultracode✦` treatment.
  - **Ultracode detection**: ultracode reports as plain `xhigh` in the payload, so the scripts detect it by scanning the session transcript (`.transcript_path`) for the most recent `/effort` command output. Sessions that never ran `/effort` fall back to the payload value.
  - The segment is hidden entirely when the current model doesn't support the effort parameter (the field is absent from the payload).
- `/statusline-edit` — handles scripts generated by older plugin versions that lack `SHOW_EFFORT`: the option is omitted from the wizard and the user is pointed at `/statusline-wizard` to regenerate with effort support.

### Fixed

- **ai-statusline** script templates — token math no longer crashes when usage token fields are `null` (jq addition of `null + number` errored; now defaulted with `// 0`) or when `context_window_size` is missing/zero (was a division-by-zero); the progress bar percentage is now clamped at 100%.
- **ai-statusline** Bash template — the rate-limit segment no longer disappears when only one of the 5h/7d windows is present in the payload; each window now renders independently, matching the PowerShell template's existing behavior.

## [2.7.0] - 2026-07-09

Marketplace-wide "aged-out" audit against native Claude Code features (July 2026): native Dynamic Workflows, auto memory (per-project MEMORY.md), native `/code-review` / `/security-review`, native `/statusline`, and Tool Search (deferred MCP schemas). Every plugin was inventoried; superseded functionality was removed or repositioned, and staleness bugs found along the way were fixed.

### Removed

#### AI-Workflow Plugin (v1.5.0 → v2.0.0) — BREAKING

- `/workflow-plan-phases` and `/workflow-implement-phases` removed — superseded by Claude Code's native Dynamic Workflows (a JavaScript runtime that orchestrates subagent fan-out with per-agent token tracking and budgets, GA ~v2.1.154). The manual 30-50k-token phase sizing and `.claude/phase-coordination/` orchestration these skills implemented is now handled natively at runtime. Both skills remain available in git history.
- README reframed around the four maintained skills: `/workflow-preflight`, `/workflow-ship`, `/workflow-principles`, `/workflow-rules`; token-budget marketing claims removed; obsolete keywords (`planning`, `phases`, `orchestration`, `sub-agents`) dropped from manifests.

#### AI-Learn Plugin (removed)

- Entire plugin removed (was v1.1.0) — Claude Code's built-in **Learning** output style (`/config` → "Output style" → "Learning") natively provides the collaborative mentor / learn-by-doing mode (with `TODO(human)` markers), and an **Explanatory** style ships alongside it. Removed outright rather than deprecated so `/learn` and `/learn-review` no longer appear in the slash-command dropdown; the plugin remains available in git history. Marketplace now lists 14 plugins.

### Changed

#### AI-Knowledge Plugin (v1.5.0 → v1.5.1)

- Repositioned against Claude Code's native auto memory (default since ~v2.1.59): the README no longer premises that knowledge is lost between sessions. New "How This Differs from Claude Code's Auto Memory" section — auto memory is Claude's personal per-machine notebook; this KB is deliberate, curated, git-versioned, team-shared institutional knowledge with an Obsidian-compatible graph and query tooling. No skills changed or deprecated.

#### AI-Security Plugin (v1.5.0 → v1.5.1)

- Rewrote the dated "Why Not Just Use `/security-review`?" README section as an honest complement-not-compete comparison: native `/security-review` and `/code-review` (effort tiers, `--fix`/`--comment`, cloud ultra mode) cover core detection; this plugin adds archived OWASP-mapped audit reports, deployed-site dependency scanning without source access, `.claude/settings.json` hardening, and npm supply-chain protection.
- `/security-scan-dependencies` — noted that MCP tool schemas (Context7) are deferred by default under Tool Search and may need on-demand loading.

#### AI-Statusline Plugin (v1.2.3 → v1.2.4)

- Repositioned as an enhancement over Claude Code's native `/statusline` command: the plugin's value is the visual progress bar with color thresholds, 5h/7d rate-limit display, cost/duration segments, granular toggles, and the `/statusline-edit` flow.
- Removed vestigial "requires Claude Code 2.1.80+" caveats; refreshed "Claude Opus 4.6" example labels to "Claude Opus 4.8".

#### AI-Git Plugin (v1.3.0 → v1.3.1)

- `/git-pr-codex-loop` — added positioning note: native `/code-review` (`--fix`, `--comment`, ultra) covers automated review-and-fix loops without external dependencies; this skill remains the right tool for repos standardized on OpenAI's Codex Code Review bot.

#### AI-Accessibility (v1.4.0 → v1.4.1), AI-Performance (v1.2.0 → v1.2.1), AI-Swift (v1.0.0 → v1.0.1)

- Auditor agents (`accessibility-auditor`, `performance-auditor`, `swift-release-auditor`) reframed from "use when context is saturated" to automated/unattended domain reviews.

### Added

#### AI-Modernize Plugin (v1.0.0 → v1.1.0)

- `modernize-auditor` agent — the `/modernize-audit` and `/modernize-scan` skills delegated to an `ai-modernize:modernize-auditor` subagent that never shipped; the agent now exists (mirrors the `security-auditor` pattern, `model: inherit`), fixing the broken delegation in both skills.

### Fixed

- **ai-git** `/git-commit-push-pr` — removed the hardcoded `Co-Authored-By: Claude Opus 4.6` commit trailer; commits now carry no Claude attribution, consistent with `/git-commit-push` and repo convention.
- **ai-workflow** `/workflow-ship` — removed the same hardcoded `Claude Opus 4.6` commit trailer.
- **ai-statusline** `/statusline-wizard` — fixed a broken reference to the renamed `statusline-setup` skill (setup workflow now resolves inline).
- **ai-security** `/security-scan-dependencies` — report template scanner version updated from the stale `v1.4.0`; `/security-supply-chain` frontmatter fixed `minimumReleaseAge` → `minimum-release-age`.
- **ai-performance** `performance-auditor` agent — fixed typos ("it's methodology" → "its methodology"; skill reference `performance-auditing` → `performance-audit`).
- **ai-geo** — README version drift corrected (badge and Plugin Details now match plugin.json v1.1.0).
- **ai-ado** (v1.3.1 → v1.3.2) — README now documents the shipped `/ado-work-items` skill (7 skills, previously 6 listed).

### Audit Notes

- Verified against official docs as still current with no native overlap: ai-learn, ai-writing, ai-compliance, ai-seo, ai-geo, ai-swift, ai-ado, ai-accessibility, ai-performance skills. No hardcoded API model IDs, token-budget claims, or removed-command references remain in any plugin.

## [2.6.0] - 2026-06-13

### Added

#### AI-Git Plugin (v1.2.0 → v1.3.0)

- `/git-pr-codex-loop` — Opens a PR for the current branch, then loops on Codex Code Review until it comes back clean: resolves each finding locally, replies, and re-requests review. Never merges — the human makes the final merge decision.
  - Opens or finds the PR for the current branch (refuses to run on `main`/`master`), matching the PR attribution style of `/git-commit-push-pr`.
  - Waits for CI to go green before involving Codex, then waits for the `chatgpt-codex-connector` bot's review to fully *settle* — Codex acknowledges with a 👀 reaction (which means "received," not "done") then trickles findings in as several comments seconds apart, so the loop waits for the summary comment (or a quiet window with no new comments) before resolving, rather than acting on the first comment.
  - Recognizes Codex's no-comment "all clear": when it finds nothing, Codex may post no review and instead add a 👍 reaction to the PR description — the loop reads the issue reactions API and treats that as a clean pass.
  - Resolves every finding worst-priority-first (P0 → P1 → P2): fixes correct findings, commits, pushes, and replies on each thread with the commit SHA + what changed (no per-thread `@codex` tag), then posts a single `@codex review` comment once the whole pass is handled — triggering exactly one fresh review instead of one per comment.
  - Reads and resolves review threads via the GitHub GraphQL API (`reviewThreads` query + `resolveReviewThread` mutation), since the REST comments endpoint cannot mark a thread resolved.
  - Loops Steps 4–5 until a pass comes back clean — Codex's summary verdict or a 👍 on the PR description — and every thread is resolved, then hands back the PR URL and a summary.
  - Guardrails: never merges, never force pushes, never opens extra PRs, makes every fix locally with Claude (never delegates to Codex — the only mention it posts is one `@codex review` per pass), stops and tells the user to enable Automatic reviews if Codex never picks the PR up, and pushes back with a reasoned reply when Codex is wrong instead of churning the diff.
- Marketplace metadata version bumped `2.5.0` → `2.6.0` (significant addition).

## [2.5.0] - 2026-06-03

### Added

#### AI-Swift Plugin (new — v1.0.0)

New plugin for Swift / iOS / macOS development whose primary job is to catch release blockers **before** they reach Xcode Cloud or TestFlight, plus reusable Swift 6 + SwiftUI quality checks. Lessons are encoded portably from a real Swift 6 / SwiftUI / XcodeGen project; no project-specific identifiers are hardcoded. Every check probes the target project's shape first (XcodeGen vs plain `.xcodeproj` vs SwiftPM vs Tuist; iOS / macOS / both; Xcode Cloud or not) and only runs the applicable checks.

- `/swift-preflight` — flagship read-only release-readiness audit. Probes project shape, then runs 8 checks and prints a categorized PASS / WARN / FAIL report with `file:line`, remedy, and a one-line "why":
  1. XcodeGen pbxproj drift from `project.yml` (bundle id / team / signing hand-edited in Xcode that a CI regen would silently revert)
  2. Static build number with no `CI_BUILD_NUMBER` stamping (duplicate-build-number TestFlight rejection) plus double-increment warning
  3. Missing / malformed `ci_scripts/ci_post_clone.sh` on a generator project (stale pbxproj on CI)
  4. macOS App Store readiness — ITMS-90242 (`LSApplicationCategoryType`), ITMS-90296 (App Sandbox), ITMS-90683 (privacy usage strings), `ITSAppUsesNonExemptEncryption` export-compliance prompt, `network.client`, hardened runtime
  5. CI test isolation — tests touching the real keychain / `UserDefaults.standard` / disk / network that break on a headless runner (`errSecAuthFailed` -25293); prescribes the seam+fake and catch-all probe+`XCTSkipIf` remedies
  6. Ad-hoc signing carrying capability entitlements that require a development certificate; plus the harmful `keychain-access-groups` own-item footgun
  7. Scheme sharing + flaky-UITest release gating (unit-test-only CI scheme recommendation)
  8. Local gate health (verify script / format-lint config presence; stale-SourceKit guidance)
- `/swift-diagnose` — reactive failure diagnostician. Paste a red Xcode Cloud log, an ITMS rejection email, or a bare code (`ITMS-90296`, `-25293`) and get the root cause + exact fix, grounded in the actual repo files when present. Catalog covers ITMS-90242/90296/90683, `errSec` keychain codes (-25293/-25300/-25308/-34018), "entitlements that require signing with a development certificate", duplicate build numbers, missing ci_scripts / unshared schemes, stale SourceKit, and the Swift 6.3.x `Binding(get:set:)` IRGen crash.
- `/swift-ci-scaffold` — opt-in writer (diff + confirm). Generates `ci_scripts/ci_post_clone.sh` (`set -e`, `cd "$CI_PRIMARY_REPOSITORY_PATH"`, `brew install xcodegen`, guarded `CI_BUILD_NUMBER` stamp before generate), proposes a unit-test-only CI scheme in `project.yml`, prints the exact App Store Connect workflow checklist (workflows live in ASC, not the repo), and optionally installs a `.githooks/pre-push` gate. Refuses to add a CI regen step when `project.yml` is missing the real bundle id / team (which regen would revert).
- `/swift-verify` — portable local gate. Detects the build system and runs `xcodegen generate` (if applicable) → `swiftformat --lint` → `swiftlint --strict` → `xcodebuild test` on the cheapest valid destination (macOS for pure-Swift), or `swift build` / `swift test` for SwiftPM. `--fix` lets SwiftFormat rewrite; `--no-test` skips the build/test stage. Swift-native specialization of `/workflow-preflight`, not a duplicate.
- `/swift-concurrency-review` — read-only Swift 6 strict-concurrency + SwiftUI idiom review of changed files: Sendability across actor boundaries, `@MainActor` witness vs nonisolated requirement, Combine/`ObservableObject` reintroduction, force-unwraps, `#Predicate` macro limits, the 6.3.x `Binding` IRGen crash, missing `#if os()` guards, and unjustified `@unchecked Sendable` / `nonisolated(unsafe)` escape hatches. Defers general bug-finding to `/code-review`.
- `swift-release-auditor` agent — runs `/swift-preflight` in fresh context for automated release-readiness review (mirrors `security-auditor` / `performance-auditor`).
- Marketplace metadata version bumped `2.4.3` → `2.5.0` (significant addition).

## [2.4.3] - 2026-04-28

### Added

#### AI-Workflow Plugin (v1.4.0 → v1.5.0)

- `/workflow-rules` — Add, remove, or list curated **behavior rules** in CLAUDE.md (cross-project, picked from a shipped library). Distinct from `/workflow-principles` (project-specific coding standards): `/workflow-rules` controls *how Claude behaves* (PR/commit hygiene, scope discipline, communication style) and is identical across projects.
  - Interactive flow via `AskUserQuestion`: choose Add / Remove / List / Cancel.
  - Cross-platform target resolution — user-level `~/.claude/CLAUDE.md` (POSIX) or `%USERPROFILE%\.claude\CLAUDE.md` (Windows), or project-level `./CLAUDE.md`.
  - Each installed rule is wrapped in `<!-- workflow-rules:id=<id> -->` comment markers so adds are idempotent and removes are precise — even after the user edits the rule's title.
  - Already-installed rules are filtered from the add picker; multi-select lets the user install many at once.
  - Diff preview + explicit confirm before any write. Never auto-creates `~/.claude/CLAUDE.md` without asking.
  - Library ships lean (10 rules across PR & Commit Hygiene, Scope Discipline, Communication Style); syncs across machines via `/plugin update`.

## [2.4.2] - 2026-04-21

### Fixed

#### AI-Knowledge Plugin (v1.4.0 → v1.5.0)

- All `/kb-*` skills — Fixed `last-updated` frontmatter bug where Claude would infer the date by incrementing the existing value (often producing a date in the future) instead of checking what today actually is. Every skill that writes `created` / `last-updated` now mandates resolving today's date once at the start of its write phase by running a shell command and reusing that single value for every write. Guessing, inferring, and incrementing are explicitly forbidden.
- All `/kb-*` skills — Cross-platform date resolution documented for each writing skill: `date +%Y-%m-%d` on macOS / Linux / WSL / Git Bash, `Get-Date -Format 'yyyy-MM-dd'` on Windows PowerShell, `powershell -NoProfile -Command ...` fallback for cmd.exe, plus Node / Python portable fallbacks. Skills walk the list until one returns a valid `YYYY-MM-DD` string, making them reliable on both macOS and Windows environments.
- All `/kb-*` skills — `last-updated` is now only bumped when the file's content actually changed. Untouched files are no longer rewritten, so drive-by date bumps during cross-reference and index passes stop happening. `/kb-upgrade` explicitly notes that already-compliant files must not be rewritten on re-runs.
- Skills covered: `kb-learn`, `kb-add`, `kb-harvest`, `kb-discover`, `kb-query`, `kb-import`, `kb-absorb`, `kb-organize`, `kb-prune`, `kb-remove`, `kb-ingest`, `kb-upgrade`, `kb-init`.

## [2.4.1] - 2026-04-18

### Changed

#### AI-GEO Plugin (v1.0.0 → v1.1.0)

- `/geo-audit` — Category 1 (llms.txt Protocol Compliance) extended with four discoverability-signal checks:
  - `<head>` `<link rel="alternate" type="text/markdown" title="llms.txt" href="/llms.txt">` presence (Medium if missing)
  - `sitemap.xml` `<url><loc>/llms.txt</loc></url>` entry presence (Medium if missing)
  - `robots.txt` `# LLM index: https://<domain>/llms.txt` comment presence (Low / informational)
  - Public directory submission to llmstxt.site and directory.llmstxt.cloud (Low / manual — never auto-detected, never Critical/High)
- `/geo-audit` — "What is GEO?" report section gained "On llms.txt discovery" subsection documenting that no major LLM provider (OpenAI, Anthropic, Perplexity, Google) has publicly committed to reading `llms.txt` as a first-class signal, marked 🧪 experimental, and listing the five stackable weak signals (root serve, head link, sitemap entry, robots comment, directory submission)
- `/geo-fix` — Safe-auto fix bucket extended with three new fixes:
  - Inject `<link rel="alternate" type="text/markdown" href="/llms.txt">` via the framework-idiomatic head API (Next.js Metadata API `alternates.types`, Nuxt `useHead`, Vue + `@unhead/vue`, Astro layout, SvelteKit `<svelte:head>`, Remix `meta` export, vanilla `<head>`) — skip if already present
  - Add `/llms.txt` entry to sitemap (Next.js `app/sitemap.ts` push, static `sitemap.xml` `<url>` block with `changefreq=monthly` + `priority=0.5`, `@nuxtjs/sitemap` `urls`, `@astrojs/sitemap` `customPages`) — skip if already present
  - Add `# LLM index: https://<domain>/llms.txt` comment to `robots.txt` with auto-derived domain (falls back to prompt when unresolvable) — skip if already present
- `/geo-fix` — New informational bucket for non-automatable actions: terminal summary prints directory-submission URLs (`llmstxt.site/submit`, `directory.llmstxt.cloud`) as a manual next step (web forms, never automated)
- `/geo-fix` — Terminal summary gained "llms.txt discovery signals" block (head link / sitemap entry / robots comment statuses + build-order warning)
- `/geo-fix` — Build-order rule codified: when both `llms.txt` and the sitemap are build-time generated, the llms.txt generator MUST run before the sitemap so the sitemap can read llms.txt's mtime (warn with suggested reordering rather than silent reshuffle)
- `/geo-llms-txt` — New Step 7.5 "Wire Discoverability Signals (post-write)" offers to add the head `link[rel=alternate]` hint, sitemap `/llms.txt` entry, and `robots.txt` comment after writing llms.txt, with framework-specific code for Next.js, Nuxt, Vue + `@unhead/vue`, Astro, SvelteKit, Remix, and vanilla HTML (each step skipped silently if already present or not applicable)
- `/geo-llms-txt` — New "Build pipeline — order dependency" subsection documents per-framework rules: Next.js Metadata API has no order issue, Astro endpoint vs static differ, Nuxt prebuild hook, Vite/SvelteKit/Remix/TanStack Start warn-don't-reshuffle
- `/geo-llms-txt` — Terminal summary gained discoverability-signal statuses and manual directory-submission URLs
- `/geo-llms-txt` — Quality Assurance Checklist extended with post-write wiring items, build-order surfacing, and directory-submission printout
- Existing LLM Knowledge Gap Corrections, examples, and Quality Assurance Checklist items preserved across all three skills — `llms-full.txt` generator logic unchanged

## [2.4.0] - 2026-04-17

### Added

#### AI-GEO Plugin (v1.0.0) — New plugin

- `/geo-audit` — Comprehensive Generative Engine Optimization audit across 10 weighted categories (llms.txt Protocol, AI Crawler Access, Content Structure, Citation-Worthiness, AI-Friendly Structured Data, Semantic Chunking, Content Freshness, Entity Optimization, Conversational Alignment, Technical AI Accessibility)
  - Auto-detects framework (Next.js, Nuxt, TanStack Start, Astro, SvelteKit, Remix, vanilla HTML) and emits framework-idiomatic guidance (static/SSR preference, markdown-accessible routes, modified-time propagation)
  - Parses `robots.txt` and distinguishes training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot, Applebot-Extended, Bytespider, Amazonbot, FacebookBot, Omgilibot) from answer/citation crawlers (ChatGPT-User, OAI-SearchBot, PerplexityBot, Perplexity-User, Claude-Web) — reports per-bot status and flags inconsistent patterns rather than prescribing a blanket policy
  - Validates `llms.txt` and `llms-full.txt` against the llmstxt.org spec (H1 title, blockquote description, markdown throughout, `.md`-companion preference, staleness vs content mtime)
  - Citation-readiness score 0-100 with grade (A+ through F) and per-category weighted scoring
  - Experimental 🧪 markers for emerging practices (speakable specification, DefinedTerm, ClaimReview, markdown companion routes) so users can apply judgment
  - Context7 MCP integration for up-to-date llms.txt spec, AI bot docs (OpenAI, Anthropic, Google, Perplexity), and latest Schema.org types; falls back to training data with explicit mode indicator and liberal 🧪 flagging
  - Timestamped reports in `/docs/geo-audit/` preserve history (never overwrites); generates `README.md` index with trend indicators (📈 📉 ➡️) and `latest.md` copy
- `/geo-fix` — Safe remediation workflow that reads `latest.md` and applies fixes in four tiers: safe-auto (add `dateModified` + `article:modified_time`, migrate microdata/RDFa to JSON-LD, wrap existing Q&A prose with FAQPage schema), intent-requiring (separate training-bot and citation-bot prompts before modifying `robots.txt`; emits framework-idiomatic output like `app/robots.ts` for Next.js), content-requiring (prompts for `sameAs` URLs, TL;DR copy, FAQ extraction — never fabricates identity URLs), larger refactors (SSR migration, paragraph restructuring, conversational heading rewording). Supports `--dry-run`.
- `/geo-llms-txt` — Generate, update, or validate `llms.txt` and `llms-full.txt`. Four modes (generate/update/validate/full-text companion). Framework-aware placement (`public/llms.txt` or route handlers for Next.js, Nuxt, Astro, SvelteKit, TanStack Start, Remix, vanilla). Validation covers spec compliance, link reachability, `.md`-companion opportunities, file size, and staleness vs content source mtime. Suggests markdown companion routes (`.md` suffix) as the single biggest post-llms.txt citation-quality improvement.
- LLM knowledge-gap corrections baked into every skill prompt: GEO is not SEO; distinguish training bots from citation bots (never blanket-block); `llms.txt` is a real emerging standard; AI engines prefer markdown; FAQPage and HowTo schemas are disproportionately cited; recency matters more than for traditional SEO; SSR/static is critical (many AI crawlers don't execute JS); entity `sameAs` disambiguation is high-value (Wikipedia/Wikidata, LinkedIn, GitHub, Crunchbase, ORCID); never cloak or serve different content to AI bots; mark emerging practices with 🧪; never fabricate `sameAs` URLs
- Cross-references the companion `ai-seo` plugin — `ai-geo` reports direct users to `/seo-audit` for traditional search coverage; overlap areas (structured data, semantic HTML, authoritativeness signals) are cross-referenced rather than duplicated

#### AI-SEO Plugin (v1.0.0) — New plugin

- `/seo-audit` — Comprehensive modern SEO audit across 9 weighted categories (deprecated patterns, modern meta tags, semantic HTML, structured data, performance signals, accessibility, URL structure, security headers, framework best practices)
  - Auto-detects framework (Next.js, Nuxt, TanStack Start, Astro, SvelteKit, Remix, vanilla HTML) and emits framework-idiomatic guidance
  - Context7 MCP integration for up-to-date Google Search Central, Schema.org, and framework SEO API docs; falls back to training data with explicit mode indicator
  - Timestamped reports in `/docs/seo-audit/` preserve history (never overwrites); generates `README.md` index with trend indicators (📈 📉 ➡️) and `latest.md` copy
  - Per-category 0-100 scores and overall grade (A+ through F)
- `/seo-fix` — Safe remediation workflow that reads `latest.md` and applies fixes in three tiers: safe-auto (deprecated tag removal, `rel="noopener noreferrer"`, `loading="lazy"`, lang/viewport/charset), content-requiring (proposes meta descriptions/titles with confirm-or-edit), larger refactors (div-soup → semantic HTML5). Supports `--dry-run`.
- `/seo-schema` — JSON-LD structured data generator and validator for Article, BlogPosting, Product, Organization, LocalBusiness, FAQPage, BreadcrumbList, Event, HowTo, Recipe, VideoObject, Person, Course, JobPosting, and composite `@graph` structures. Emits framework-idiomatic injection code.
- LLM knowledge-gap corrections baked into every skill prompt: never generate `<meta name="keywords">` (deprecated 2009, Bing spam signal), never recommend X-UA-Compatible, IE conditionals, jQuery, `float` layouts, `<b>`/`<i>` for emphasis, XHTML doctype, FID optimization (replaced by INP March 2024), or separate mobile subdomains; always prefer JSON-LD over microdata/RDFa

## [2.3.4] - 2026-04-06

### Added

#### AI-Knowledge Plugin (v1.4.0)

- `/kb-upgrade` - Comprehensive KB upgrade command (replaces `/kb-obsidian`)
  - Absorbs all `/kb-obsidian` functionality (Related body links, global learnings migration, index/log creation, folder reorganization)
  - Standardizes "When to Load" column from vague free-text to structured `scope-globs — keywords` format for efficient dynamic context loading
  - Updates CLAUDE.md preamble with explicit 4-point matching instructions (pinned, scope patterns, keywords, _index.md fallback)
  - Adds loading notification directive — Claude now tells users when loading KB files (e.g., `📖 Loading KB: api-conventions.md`)
  - Adds Scope column to `_index.md` All Pages table for routing context
  - Suggests scope patterns for KB files with empty/missing scope
  - Re-runnable and idempotent — safe to run after plugin updates or any time to verify KB health

- `/kb-load` - Manually load KB articles into the current conversation
  - Accepts filename, topic name, or tag filter (e.g., `/kb-load api-conventions`, `/kb-load tag:testing`)
  - Interactive picker when no argument provided
  - Offers to follow `related` cross-references one level deep
  - Displays `📖 Loading KB:` notifications consistent with automatic loading
  - Use when Claude hasn't automatically loaded a KB file you need mid-conversation

### Changed

#### AI-Knowledge Plugin (v1.4.0)

- **Structured "When to Load" format** — All KB commands now generate structured loading criteria: backtick-wrapped scope globs + topic keywords (e.g., `` `src/api/**`, `*.controller.ts` — api, rest, middleware ``). This replaces vague free-text like "When working in packages/api/" and enables efficient dynamic context matching.
- **`scope` field supports arrays** — The frontmatter `scope` field now accepts both a single string (`scope: "src/api/**"`) and an array of strings (`scope: ["src/api/**", "*.controller.ts"]`) for matching multiple file patterns.
- **CLAUDE.md preamble improved** — The Knowledge Base section preamble now includes explicit instructions for how Claude should match scope patterns, keywords, and pinned entries, plus a loading notification directive.
- **`_index.md` includes Scope column** — The All Pages table now has a Scope column showing each article's file path matching patterns.
- **`kb-organize` refreshes "When to Load"** — Reorganizing files now also regenerates the "When to Load" column values from frontmatter.

### Removed

- `/kb-obsidian` — All functionality absorbed into `/kb-upgrade`

## [2.3.3] - 2026-04-05

### Added

#### AI-Knowledge Plugin (v1.3.0)

- `/kb-query` - Query the knowledge base and synthesize answers from multiple KB files
  - Reads `_index.md` to find relevant pages, then drills into individual articles
  - Synthesizes comprehensive answers with `[[wiki-link]]` citations to source KB files
  - Flags contradictions between KB files and gaps in coverage
  - Offers to **file answers back as new KB articles** so explorations compound into the knowledge base
  - Filed answers include `type: synthesis`, `query`, and `sources` frontmatter fields for provenance
  - Inspired by Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern

- `/kb-obsidian` - One-time migration to upgrade and make an existing KB Obsidian-compatible
  - Adds `## Related` body sections with `[[wiki-links]]` for Obsidian graph view and link navigation
  - Migrates inline `### Global Learnings` from CLAUDE.md to `docs/kb/_global-learnings.md`
  - Generates `docs/kb/_index.md` — a categorized catalog of all KB articles with one-line summaries
  - Creates `docs/kb/_log.md` — a chronological record of KB operations
  - Offers to reorganize flat KB files into category folders (architecture/, conventions/, testing/, etc.)
  - Audits and fixes frontmatter health issues
  - Fully backwards-compatible — handles all older KB structures

- **`_index.md` — Knowledge Base Index** - Auto-generated, pinned catalog of all KB articles organized by category with one-line summaries. The LLM reads this first to find relevant pages before drilling into individual articles. Created by `/kb-init` and maintained by all `/kb-*` commands.

- **`_log.md` — Activity Log** - Append-only chronological record of KB operations (ingests, queries, prunes, etc.). Provides a timeline of how the knowledge base evolved. Created by `/kb-init` and appended to by all `/kb-*` commands.

- `/kb-organize` - Standalone folder reorganization for existing flat KB structures
  - Analyzes flat KB files and suggests category folders based on tags and content
  - Common categories: architecture/, conventions/, testing/, tools/, external/, domain/
  - Preview-first — shows all proposed moves before executing
  - Updates CLAUDE.md table paths and `_index.md` after reorganization
  - Does not modify `[[wiki-links]]` (they resolve by name, not path)

### Changed

#### AI-Knowledge Plugin (v1.3.0)

- **Subfolder organization** - All `/kb-*` commands that create new KB files now prefer placing them in category subfolders (e.g., `docs/kb/architecture/`, `docs/kb/conventions/`, `docs/kb/testing/`) instead of flat in the root. Existing flat structures continue to work. `/kb-obsidian` offers to reorganize flat files into folders.
- **Obsidian-compatible Related Links** - All `/kb-*` commands that create or update KB files now maintain a `## Related` section at the end of the file body with `[[wiki-links]]` mirroring the `related` frontmatter field. Obsidian does not parse frontmatter values as navigable links, so body links are required for graph view edges and link navigation to work.
- **Global Learnings as dedicated KB file** - Global learnings are now stored in `docs/kb/_global-learnings.md` (a pinned KB file) instead of inline in CLAUDE.md's `### Global Learnings` section. This makes global learnings visible in Obsidian, searchable as a regular KB file, and eliminates duplication. Affects `/kb-init`, `/kb-learn`, `/kb-add`, `/kb-search`, `/kb-list`, and `/kb-prune`. Existing inline global learnings are preserved and can be migrated with `/kb-obsidian`.
- **Index and log maintenance** - All `/kb-*` commands that modify KB files now update `_index.md` and append to `_log.md` (conditionally — only if the files exist, for backwards compatibility).
- **Cross-reference cleanup now includes body links** - `/kb-remove` and `/kb-prune` now update both `related` frontmatter AND `## Related` body sections when cleaning up cross-references.
- **kb-prune detects out-of-sync Related sections** - Cross-reference integrity checks now flag KB files where the `## Related` body section doesn't match the `related` frontmatter.
- **kb-list and kb-search detect legacy global learnings** - These commands now check for and flag legacy inline `### Global Learnings` sections in CLAUDE.md, suggesting `/kb-obsidian` for migration.

## [2.3.2] - 2026-04-03

### Added

#### AI-Knowledge Plugin (v1.2.0)

- `/kb-harvest` - Harvest knowledge from external sources into the KB system
  - Supports local directories, individual files, glob patterns, and web URLs as sources
  - Scans sibling git repos (e.g., `C:/Source/*/docs/**/*.md`) for cross-repo knowledge ingestion
  - Fetches and distills web pages (wikis, Confluence, internal docs) via URL
  - Auto-tags with `module:{name}` based on source directory structure for filtering by module
  - Tracks provenance via `source` frontmatter field (original path or URL) for future re-harvesting
  - Discovery report with pre-checked/unchecked sources and batch selection
  - Per-article content preview and approval before writing to disk
  - Distills content into concise, actionable KB format (not copy-paste)
  - Detects topic overlap with existing KB files and proposes appending
  - Registers entries in CLAUDE.md Knowledge Base table
  - Preserves all source files and URLs (never modifies originals)

- `/kb-discover` - Analyze source code to extract implicit knowledge into KB articles
  - Mines source code for architecture patterns, naming conventions, API contracts, error handling, config structures, data models, and testing patterns
  - Supports targeted analysis (specific directories), focus areas (topics), or full codebase scan with intelligent sampling
  - Auto-detects tech stack and prioritizes analysis targets accordingly
  - Groups findings into coherent KB articles (not raw category dumps)
  - Per-article draft preview and approval — user sees the full distilled content before any file is written
  - Tracks provenance via `discovered-from` frontmatter field for re-discovery when code evolves
  - Evidence-based only — requires observed repetition, never fabricates patterns from single occurrences
  - Right-sizes articles to 50-150 lines of distilled rules for context-friendly loading

## [2.3.1] - 2026-04-03

### Added

#### AI-Knowledge Plugin (v1.1.0)

- `/kb-ingest` - Ingest specific markdown files from anywhere in the project into the KB, as a targeted alternative to `/kb-absorb`
  - Accepts one or more file paths (e.g., `/kb-ingest docs/api-guide.md`)
  - Distills content into concise, actionable KB format with proper frontmatter
  - Detects overlap with existing KB files and proposes appending instead of creating duplicates
  - Registers new KB entries in the CLAUDE.md Knowledge Base table
  - Preserves source files (never modifies or deletes originals)

### Fixed

#### AI-Knowledge Plugin (v1.1.0)

- **Fixed pinned file loading instruction in kb-init** - The CLAUDE.md template previously told Claude to check frontmatter of every KB file to find pinned entries, defeating the purpose of the dynamic loading table. Now correctly directs Claude to use the "When to Load" column ("Always (pinned)") as the source of truth

## [2.3.0] - 2026-04-02

### Added

#### AI-Knowledge Plugin (v1.0.0) - NEW PLUGIN

- **New plugin for knowledge base management** - Capture conversation learnings, maintain topic-specific KB files, and dynamically reference institutional knowledge in CLAUDE.md
- `/kb-init` - Initialize the Knowledge Base section in CLAUDE.md and create `docs/kb/` directory (idempotent)
- `/kb-learn` - Analyze conversation to extract learnings, best practices, and institutional knowledge into KB files
- `/kb-add` - Quickly add a learning or rule to the KB with interactive location picker
- `/kb-import` - Register existing KB files in CLAUDE.md (accepts file path or scans for unregistered files, adds missing frontmatter)
- `/kb-list` - List all registered KB files with status, tags, dates, pinned status, and cross-references
- `/kb-search` - Search across KB files by keyword, topic, or tag (`tag:security`)
- `/kb-prune` - Interactive cleanup: stale refs, duplicates, merges, frontmatter health, cross-reference integrity
- `/kb-auto` - Toggle automatic knowledge capture at end of conversations (per-project)
- `/kb-absorb` - Migrate existing CLAUDE.md sections and docs/ content into the KB system with interactive approval
- `/kb-remove` - Remove a KB file and its CLAUDE.md reference (accepts optional path or interactive selection)
- All KB files use YAML frontmatter with `tags`, `related`, `created`, `last-updated`, `pinned`, and `scope` fields
- Cross-references between KB files via `related: [[other-file]]` frontmatter for linked knowledge loading
- Pinned KB files (`pinned: true`) are always loaded regardless of work context

## [2.2.2] - 2026-03-31

### Fixed

#### AI-ADO Plugin (v1.3.1)

- **Fixed skill name parsing** - Changed `ado-work-items` skill name from `Azure DevOps Work Items` (with spaces) to `ado-work-items` so Claude Code can parse it correctly (fixes #8)

## [2.2.1] - 2026-03-31

### Fixed

#### AI-Statusline Plugin (v1.2.3)

- **Fixed rate limit percentage display** - Rate limit percentages now round to 2 decimal places instead of showing long floating-point numbers (e.g., `5h:12.35%` instead of `5h:12.345678%`)
  - Bash: uses jq `(. * 100 | round) / 100` for rounding, extracts integer part for color threshold comparisons
  - PowerShell: uses `[math]::Round($val, 2)` instead of `[int]` cast which truncated to whole numbers

## [2.2.0] - 2026-03-31

### Added

#### AI-Security Plugin (v1.5.0)

- `/security-supply-chain` new skill for hardening projects against npm supply chain attacks
  - Detects package manager (pnpm, npm, Yarn, Bun) and validates compatibility
  - Configures pnpm's `minimum-release-age` in `.npmrc` to quarantine newly published packages
  - Interactive timeframe selection with previews (24 hours, 3 days, 7 days, or custom)
  - Scans CI/CD configs for frozen lockfile usage and offers to add `frozen-lockfile=true`
  - Checks pnpm version and offers upgrade if below 10.16.0 minimum
  - Recommends pnpm migration for npm/Yarn/Bun users who lack quarantine protection
  - Creates two defense layers: time-based quarantine (local dev) + frozen lockfile (CI/CD)

## [2.1.0] - 2026-03-22

### Added

#### AI-Modernize Plugin (v1.0.0) - NEW PLUGIN

- **New plugin for codebase modernization assessment** - Identifies technical debt, anti-patterns, and quality issues from older AI-generated or legacy code

- `/modernize-audit` interactive skill for comprehensive modernization assessment
  - Guided configuration: AI tool history, codebase era, tech stack detection, category selection, scope, severity threshold
  - 12 assessment categories: SOLID/DRY/KISS violations, type safety, error handling, security, performance, testing, architecture, frontend debt, dependency health, AI hallucination artifacts, modern pattern gaps, configuration/DevOps
  - Modernization Score (0-100) with category breakdown
  - AI-assisted remediation time estimates (not manual development time)
  - Phased modernization roadmap with prioritized checklist
  - "Why Older AI Models Did This" educational context for each finding
  - Delegates to `ai-modernize:modernize-auditor` subagent for deep analysis

- `/modernize-scan` quick scan skill for fast, targeted assessments
  - Accepts file or directory path argument (e.g., `/modernize-scan ./src`)
  - Runs all categories with default settings, no interactive questions
  - Auto-detects technology stack
  - Produces abbreviated report with same scoring and estimate format

- Reports saved to `/docs/modernize/` with timestamped filenames

#### AI-Workflow Plugin (v1.4.0)

- `/workflow-principles` new skill for generating context-aware Development Principles in CLAUDE.md
  - Automated project discovery: detects monorepo structure, tech stack, frameworks, validation libraries, state management, testing tools
  - Interactive configuration: principle categories (SOLID, DRY, KISS, YAGNI, modularity, components, type safety, error handling, testing)
  - Monorepo-aware: detects shared packages, maps dependency direction, generates shared package rules with real package names
  - Frontend-aware: generates component architecture rules tailored to detected framework (React, Vue, Angular, Svelte)
  - Smart merge: appends, replaces, or merges with existing CLAUDE.md content
  - Supports both project CLAUDE.md and user-level ~/.claude/CLAUDE.md
  - Custom rules support for project-specific conventions
  - Uses real package names, paths, and library names from the detected project (never generic placeholders)

#### AI-Compliance Plugin (v1.0.0) - NEW PLUGIN

- **New plugin for software license compliance auditing** - Detects open-source licenses, flags legal risks, and generates attribution files

- `/compliance-license-audit` interactive skill for comprehensive license compliance audit
  - Auto-detects project license with confirmation
  - Scans all dependency manifests across 8 package ecosystems (npm, pip, NuGet, Go, Rust, Ruby, PHP, Java)
  - Classifies licenses: Permissive, Weak Copyleft, Strong Copyleft, Unknown/None
  - License compatibility analysis against the project's own license
  - Flags copyleft contamination risks with configurable risk tolerance
  - Optional transitive dependency analysis via lock files
  - Source code scanning for license headers and vendored/copied code
  - License Compliance Score (0-100)
  - Identifies unfulfilled license obligations (missing NOTICE files, attribution)
  - Provides alternative components for incompatible dependencies

- `/compliance-notice-generate` interactive skill for generating attribution files
  - Four output formats: NOTICE, THIRD-PARTY-NOTICES.md, ATTRIBUTION.md, licenses.json
  - Configurable scope: production only, all dependencies, or custom groups
  - Optional full license text inclusion
  - Extracts actual copyright notices from LICENSE files
  - Handles dual-licensed packages and license exceptions
  - Detects existing attribution files with replace/create-alongside options

- Reports saved to `/docs/compliance/` with timestamped filenames

## [2.0.2] - 2026-03-19

### Added

#### AI-Statusline Plugin (v1.2.2)

- **Added rate limit usage display** - Shows 5-hour and 7-day rate limit percentages with color-coded thresholds (green <50%, yellow 50-79%, red 80%+)
  - New `SHOW_RATE_LIMITS` configuration option (enabled by default)
  - Reads `rate_limits.five_hour.used_percentage` and `rate_limits.seven_day.used_percentage` from the statusline JSON input
  - Requires Claude Code 2.1.80+ (gracefully hidden on older versions where the field is absent)
  - Updated both Bash and PowerShell script templates
  - Added to `/statusline-wizard` and `/statusline-edit` question flows

## [2.0.1] - 2026-02-17

### Fixed

#### AI-Statusline Plugin (v1.2.1)

- **Fixed PowerShell script template bugs**
  - Fixed stdin reading using reserved `$input` automatic variable; replaced with `[System.Console]::In.ReadToEnd()` so the script actually receives JSON data when invoked via `-File`
  - Fixed progress bar using ASCII `+`/`-` instead of Unicode `▓`/`░` to match bash template and documentation
  - Fixed segment separator using `" | "` instead of `" · "` to match bash template and README examples
  - Fixed unquoted paths in `Split-Path` and `git -C` that would break on directories with spaces
  - Fixed confusing cost format string `'${0:F2}'` that resembles a variable reference; clarified with string concatenation
  - Fixed Unicode character encoding by setting `[Console]::OutputEncoding` to UTF-8 and using `[char]` codes instead of literal Unicode in source file

## [2.0.0] - 2026-02-16

### Added

#### AI-Writing Plugin (v1.0.0)

- **New plugin for writing quality tools**
  - Detect and remove signs of AI-generated writing from text
  - Based on Wikipedia's "Signs of AI writing" guide maintained by WikiProject AI Cleanup

- `/writing-humanize` skill for removing AI writing patterns
  - Identifies 24 documented AI writing patterns across 6 categories: content, language/grammar, style, communication, filler/hedging, and personality
  - Rewrites problematic sections with natural alternatives while preserving meaning
  - Detects inflated significance, promotional language, superficial -ing analyses, vague attributions, overused AI vocabulary, em dash overuse, rule of three, negative parallelisms, sycophantic tone, and more
  - Includes full before/after examples for each pattern category

#### AI-Workflow Plugin (v1.3.0)

- **Added `/workflow-ship` skill for end-to-end shipping workflow**
  - Runs preflight checks (typecheck, lint, tests) via `/workflow-preflight`
  - Auto-fixes linting and formatting issues, bails early if fixes were applied so user can review
  - Interactive branch selection with `AskUserQuestion` (prevents direct commits to main/master)
  - Commits with proper Co-Authored-By trailer and HEREDOC formatting
  - Pushes to remote with automatic upstream tracking setup
  - Creates PR with dynamic target branch selection (detects staging/main availability)
  - PR body includes summary bullets, test plan, and Claude Code attribution
  - Safety guards: never force pushes, never skips preflight, never commits secrets

### Changed

#### All Plugins

- **Migrated all commands to skills** - eliminated `commands/` directories across all 8 remaining plugins
  - All 21 slash commands now use the skills system exclusively, removing duplicate entries
  - Standalone commands converted to skill directories with `SKILL.md` files
  - Command+skill pairs merged into unified skill files (command workflow first, skill expertise below)
  - All skills include `disable-model-invocation: true` to prevent auto-invocation
  - Slash command names remain unchanged; no user-facing changes to invocation

#### AI-Accessibility Plugin (v1.4.0)

- Merged `/accessibility-audit` command into `accessibility-audit` skill
- **Overhauled accessibility audit skill for conciseness, WCAG 2.2 coverage, and pattern alignment with peer plugins**
  - Reduced SKILL.md from 1542 to 787 lines (~49% reduction) while preserving all functional content
  - Added WCAG 2.2 criteria to 4 expertise areas: Keyboard (SC 2.4.11, 2.4.13), Forms (SC 3.3.7, 3.3.8, 3.3.9), Interactive (SC 3.2.6), Responsive (SC 2.5.7, 2.5.8)
  - Added "WCAG 2.2 New Criteria" subsection with all 9 new success criteria and note on SC 4.1.1 Parsing removal
  - Removed standalone "Playwright MCP Visual Accessibility Testing" expertise area (area 9); Playwright workflow consolidated into Audit Methodology
  - Removed standalone "Code Remediation Examples" section (239 lines); findings already include remediation blocks
  - Removed "Component-Level Accessibility Assessment" from report template (duplicated findings section)
  - Reduced report template from 734 to ~186 lines with 2 format-demonstrating sample findings and clear placeholders
  - Consolidated Audit Methodology from 137 to ~48 lines with numbered checklists referencing expertise areas by name
  - Replaced "elite Accessibility Scanner" intro with professional, concise description
  - Tightened severity framework to criteria-only descriptions matching security-audit pattern
  - Added 3 concise before/after examples (Form Labels, Focus Indicators, ARIA Widget Pattern) replacing 6 verbose examples
  - Trimmed Best Practices (8 to 6), QA Checklist (10 to 8), Context-Aware (5 to 4), removed closing paragraph from Communication
- **Fixed agent skill reference**: `accessibility-auditing` to `accessibility-audit` in `accessibility-auditor` agent

#### AI-ADO Plugin (v1.3.0)

- Converted 6 commands to skills: `/ado-init`, `/ado-create-feature`, `/ado-create-story`, `/ado-create-task`, `/ado-log-story-work`, `/ado-timesheet-report`

#### AI-Git Plugin (v1.2.0)

- Converted 2 commands to skills: `/git-init`, `/git-commit-push`
- **Added `/git-commit-push-pr` skill for commit, push, and PR workflow**
  - Interactive branch selection with `AskUserQuestion` (prevents direct commits to main/master)
  - Commits with proper Co-Authored-By trailer and HEREDOC formatting
  - Pushes to remote with automatic upstream tracking setup
  - Creates PR with dynamic target branch selection (detects staging/main availability)
  - PR body includes summary bullets, test plan, and Claude Code attribution
  - Lightweight alternative to `/workflow-ship` without preflight checks
  - Safety guards: never force pushes, never commits secrets
- **Hardened `/git-commit-push` skill with safety improvements from `/git-commit-push-pr`**
  - Branch safety: blocks commits directly to main/master, suggests creating a feature branch
  - Smart file staging: prefers specific files by name over `git add .` or `git add -A`
  - Secrets detection: skips `.env`, `credentials.*`, `*.key`, `*.pem`, and other secret-like files
  - Upstream tracking: checks for remote tracking branch and uses `-u` flag when needed
  - HEREDOC formatting: uses HEREDOC for commit messages to ensure proper formatting
  - No-changes guard: detects empty state and stops early
  - Explicit safety rules: never force push, never use `git status -uall`
  - Structured step-by-step flow replacing flat numbered list
- **Improved `/git-init` skill with expanded technology support and lock file handling**
  - Added Swift/iOS detection (`Package.swift`, `*.xcodeproj`, `*.xcworkspace`) with Xcode, SPM, CocoaPods, Carthage, and Fastlane patterns
  - Added Flutter/Dart detection (`pubspec.yaml`) with platform-specific patterns for Android and iOS build artifacts
  - Added C/C++ detection (`CMakeLists.txt`, `Makefile`, `*.vcxproj`, `meson.build`) with compiled object and CMake patterns
  - Added Deno detection (`deno.json`, `deno.jsonc`, `deno.lock`)
  - Added Nuxt-specific build outputs (`.output/`, `.nitro/`, `.data/`) to Node.js patterns
  - Fixed Rust `Cargo.lock` handling: now commented out with guidance (commit for apps, ignore for libraries)
  - Fixed PHP `composer.lock` handling: now commented out with guidance (commit for apps, ignore for libraries)
  - Fixed Python `*.ipynb`: changed from default-ignore to commented out (many projects commit notebooks)
  - Fixed Go `go.work`: changed from default-ignore to commented out (some teams commit it)
  - Added `.env.template` and `.env.sample` negation patterns alongside `.env.example`
  - Updated lock file handling docs to cover Rust and PHP alongside Node.js

#### AI-Learn Plugin (v1.1.0)

- Converted 2 commands to skills: `/learn`, `/learn-review`

#### AI-Performance Plugin (v1.2.0)

- Merged `/performance-audit` command into `performance-audit` skill
- **Overhauled performance audit skill for technology-agnostic, modern analysis**
  - Replaced .NET-centric report template with stack-agnostic placeholders that adapt to any project
  - Removed pre-filled example findings (P-001 through P-007) from template; agent now discovers real findings only
  - Added Core Web Vitals (LCP, INP, CLS) as primary frontend metrics, replacing outdated FCP/TTI focus
  - Added severity scoring criteria with 1.0-10.0 scale, defined thresholds, and weighted scoring factors
  - Added framework-aware frontend guidance for React, Vue, Svelte, and Angular (previously React-only)
  - Added new "Concurrency and Thread Safety" section covering race conditions, deadlocks, connection pool exhaustion, and event loop blocking
  - Added new "Memory Performance" section with platform-specific patterns for JavaScript/Node.js and managed languages (.NET, Java, Go)
  - Added new "Observability" section covering metrics, logs, and distributed tracing (OpenTelemetry, Jaeger)
  - Added streaming/SSR performance guidance (React Server Components, Nuxt, SvelteKit, edge rendering)
  - Added GraphQL performance patterns (query depth limiting, DataLoader, persisted queries)
  - Added bundle analysis and tree-shaking to asset optimization guidance
  - Added Node.js event loop blocking example to skill examples
  - Enhanced asset loading example with modern formats (AVIF, WebP) and `<picture>` element
  - Added concurrency anti-patterns section (shared mutable state, deadlocks, connection pool exhaustion)
  - Expanded QA checklist with rollback planning, realistic data volume testing, and error path verification
  - Added template requirements for stack detection and instructions to tailor findings to project technology

#### AI-Security Plugin (v1.4.0)

- Converted `/security-init` command to skill
- Merged `/security-audit` command into `security-audit` skill
- Merged `/security-scan-dependencies` command into `security-scan-dependencies` skill
- **Overhauled security audit skill with modern attack coverage and placeholder-based templates**
  - Replaced hardcoded fake example data in report template (e.g., `src/Website.Data/Services/UserService.cs:45`) with placeholder guidance pattern (`[exact/file/path.ext:line_number]`) to prevent models from copying template examples verbatim
  - Added explicit template requirements: replace all bracketed placeholders, tailor code to detected stack, show "No [severity] issues identified" for empty severity levels
  - Added severity scoring table with 1.0-10.0 scale, defined thresholds, criteria, examples, and weighted scoring factors (exploitability, impact scope, data sensitivity, attack complexity, blast radius)
  - Added new "Supply Chain Security" section covering dependency confusion, typosquatting, lock file integrity, build pipeline secrets, Dockerfile security, and GitHub Actions injection
  - Added new "Modern API Attack Vectors" section covering GraphQL introspection/batching/depth attacks, WebSocket auth/rate limiting, SSRF cloud metadata endpoints, and API key leakage in client bundles
  - Added new "Modern Authentication Patterns" section covering passkeys/WebAuthn, OAuth 2.1/PKCE, JWT algorithm confusion, token lifecycle, and session fixation in SPAs
  - Added "Technology-Specific Security Considerations" section with language-specific vulnerabilities for Node.js (prototype pollution, ReDoS), Python (pickle, SSTI), .NET (XXE, BinaryFormatter), and Go (request smuggling, goroutine races)
  - Added 2 new examples: JWT algorithm confusion (JavaScript) and SSRF prevention (Python), bringing total to 5 multi-language examples
  - Added `allowed-tools` frontmatter to all 3 skills
- **Overhauled dependency scanning skill with expanded library detection and placeholder templates**
  - Replaced hardcoded findings (jQuery CVE, Bootstrap CVE, WordPress version, CSP header, Referrer-Policy examples) with placeholder guidance patterns
  - Fixed incorrect Context7 tool reference: `mcp__context7__get-library-docs` to `mcp__context7__query-docs`
  - Updated scanner version from v1.0 to v1.4.0 in report template
  - Expanded UI framework detection: added Solid.js, Lit, Alpine.js, HTMX, Qwik
  - Renamed "Server Frameworks" to "Meta-Frameworks" and added Remix, SvelteKit, Astro
  - Added meta-framework detection methods (Next.js `__NEXT_DATA__`, Nuxt `__NUXT__`, Remix `__remixContext`, SvelteKit `__sveltekit_`, Astro `astro-island`, Gatsby `___gatsby`)
  - Added headless CMS detection: Strapi, Sanity, Contentful, Payload CMS
  - Expanded build tool detection: added esbuild, SWC, Turbopack
  - Expanded analytics detection: added Plausible, PostHog
  - Added recent CVE examples: Lodash prototype pollution (CVE-2021-23337), Next.js SSRF (CVE-2024-34351), jsonwebtoken (CVE-2022-23529), Axios SSRF, Angular.js EOL
- **Enhanced security-init skill with expanded technology support**
  - Added Deno detection (`deno.json`, `deno.lock`) with `.deno/**` deny patterns
  - Added Swift/iOS detection (`Package.swift`, `*.xcodeproj`) with `.build/**`, `DerivedData/**`, `Pods/**` deny patterns
  - Added Kotlin/Android detection (`build.gradle.kts`, `AndroidManifest.xml`) with `build/**`, `.gradle/**`, `local.properties` deny patterns
  - Added Terraform/IaC detection (`*.tf`, `*.tfvars`) with `*.tfstate`, `.terraform/**` deny patterns
  - Added Kubernetes detection (`kustomization.yaml`, `Chart.yaml`) with `**/secrets.yaml` deny patterns
  - Added base security patterns: CI/CD secrets (`.github/secrets/**`), package manager auth (`.npmrc`, `.yarnrc.yml`), deployment configs (`.vercel/**`, `.netlify/**`)
  - Added post-install verification step to confirm settings were saved correctly
- **Fixed agent skill references**
  - `security-auditor` agent: `security-auditing` to `security-audit`, fixed `it's` to `its`, expanded focus areas with modern attack vectors
  - `security-dependency-scanner` agent: `security-dependency-scanning` to `security-scan-dependencies`, expanded focus areas with meta-frameworks, headless CMS, and build tools

#### AI-Statusline Plugin (v1.2.0)

- Merged `/statusline-wizard` command into `statusline-wizard` skill
- Converted `/statusline-edit` command to skill

#### AI-Workflow Plugin (v1.3.0)

- Merged `/workflow-plan-phases` command into `workflow-plan-phases` skill
- Merged `/workflow-implement-phases` command into `workflow-implement-phases` skill
- Merged `/workflow-preflight` command into `workflow-preflight` skill
- Renamed `/ship` skill to `/workflow-ship` for naming consistency

### Removed

#### AI-Plugins Plugin

- **Removed ai-plugins plugin entirely** - Claude Code handles plugin creation natively

## [1.9.1] - 2026-01-18

### Added

#### AI-Workflow Plugin (v1.1.0)

- **Added security scanning detection to `/workflow-preflight` command**
  - Detects and runs `pnpm audit`, `npm audit`, `yarn audit` for dependency vulnerability scanning
  - Detects `eslint-plugin-security` in devDependencies and notes when security linting is active
  - Universal Semgrep detection via multiple sources:
    - Package.json scripts (e.g., `pnpm run semgrep`)
    - Config files: `.semgreprc.yml`, `.semgrep.yml`, `semgrep.yml`, `.semgrep/`
    - CI workflows: `.github/workflows/*.yml` (extracts `--config` flags)
    - README.md documentation (Security sections)
    - Local CLI availability
    - Docker fallback when semgrep CLI not installed
  - Added Python (`pip-audit`, `safety`) and Rust (`cargo audit`) dependency scanning
  - Updated preflight skill with security scanning quick reference table

## [1.9.0] - 2026-01-14

### Added

#### AI-Learn Plugin (v1.0.0)

- **New plugin for Socratic learning mode**
  - Transforms Claude from code generator to patient coding mentor
  - Guides users through problem-solving without providing direct answers
  - Based on productive struggle methodology for retained knowledge

- `/learn` command for activating teaching mode
  - 5-phase teaching flow: Assessment, Foundation, Guided Implementation, Error Discovery, Reinforcement
  - Socratic questioning instead of direct answers
  - Hints and guidance rather than solutions
  - Escape hatch for users who explicitly request answers

- `/learn-review` command for Socratic code review
  - Reviews code through targeted questions
  - Helps users discover bugs by tracing through edge cases
  - Probes design decisions to deepen understanding
  - Question banks for logic, performance, readability, and security concerns

## [1.8.0] - 2025-12-18

### Added

#### AI-Accessibility Plugin (v1.3.0)

- **Added Section 508 / WCAG 2.0 AA option** to `/accessibility-audit` command
  - New "508 / WCAG 2.0 AA" option in WCAG version selection
  - Supports US federal accessibility requirements aligned with WCAG 2.0 Level AA

## [1.7.1] - 2025-12-17

### Fixed

#### AI-Statusline Plugin (v1.1.1)

- **Fixed PowerShell progress bar using incompatible Unicode characters**
  - Replaced `▓` and `░` with ASCII-compatible `#` and `-` characters
  - Ensures progress bar displays correctly on Windows environments

## [1.7.0] - 2025-12-16

### Added

#### AI-Statusline Plugin (v1.1.0)

- **New plugin for custom status line configuration**
  - Interactive setup wizard for configuring Claude Code's status line
  - Cross-platform support (bash for Mac/Linux, PowerShell for Windows)
  - Visual progress bar for context usage with color-coded thresholds
  - 9 configurable display options with sensible defaults

- `/statusline-wizard` command for interactive status line setup
  - Multi-step wizard using AskUserQuestion for configuration
  - Automatic OS detection for appropriate script selection
  - Backs up existing scripts and settings before overwriting
  - Makes scripts executable on Mac/Linux with `chmod +x`

- `/statusline-edit` command for editing existing configuration
  - Detects existing status line script and reads current settings
  - Pre-selects wizard options based on current configuration values
  - Updates only the configuration variables, preserving script logic
  - Directs users to `/statusline-wizard` if no script exists

- `statusline-setup` skill with complete script templates
  - Bash script template with all configurable variables
  - PowerShell script template with all configurable variables
  - Setup workflow documentation

- Configurable elements:
  - Model name (e.g., "Claude Opus 4.5")
  - Token count (e.g., "50k/100k")
  - Progress bar with percentage
  - Current directory
  - Git branch
  - Session cost (hidden by default)
  - Session duration
  - Current time
  - Claude Code version

## [1.6.3] - 2025-12-13

### Fixed

#### AI-Workflow Plugin (v1.0.3)

- **Fixed `/workflow-implement-phases` not using sub-agents for phase implementations**
  - Added explicit "Critical Requirements" section mandating Task() sub-agent usage for every phase
  - Added "CRITICAL: Mandatory Sub-Agent Requirement" section to implement-phases skill
  - Clarified orchestrator role: read plans, analyze dependencies, spawn sub-agents only
  - Added correct/wrong pattern examples showing Task() usage vs direct implementation
  - Updated parallel and sequential execution patterns with explicit Task() call examples
  - Prevents main agent from implementing phases directly, ensuring context isolation

## [1.6.2] - 2025-12-12

### Fixed

#### AI-Workflow Plugin (v1.0.2)

- **Fixed `/workflow-plan-phases` proceeding to implementation after creating plan**
  - Added explicit "Instructions" section with step-by-step workflow
  - Added "Important" section emphasizing planning-only scope
  - Command now stops after presenting the plan and directs users to `/workflow-implement-phases` for execution
  - Updated skill file with "IMPORTANT: Planning Only — Do Not Implement" section

- **Fixed `/workflow-implement-phases` not reading the plan file argument**
  - Added explicit "Instructions" section telling Claude to read the plan file
  - Added automatic plan discovery: if no file provided, searches `docs/plans/` and lets user pick
  - Plan file argument is now optional (defaults to searching `docs/plans/`)
  - Updated workflow step 1 to explicitly use Read tool for plan document

## [1.6.1] - 2025-12-10

### Changed

#### All Plugins

- **Added YAML frontmatter to all command files** with `name` and `description` attributes
  - Standardizes command metadata across all 17 commands in 7 plugins
  - Enables better command discovery and documentation
  - Follows the pattern established by ai-workflow plugin

#### AI-Workflow Plugin (v1.0.1)

- **Renamed commands to use `workflow-` prefix** for consistency with other plugins
  - `/plan-phases` → `/workflow-plan-phases`
  - `/implement-phases` → `/workflow-implement-phases`
  - `/preflight` → `/workflow-preflight`

## [1.6.0] - 2025-12-10

### Added

#### AI-Workflow Plugin (v1.0.0)

- **New plugin for development workflow automation**
  - Phase-based planning and implementation orchestration for efficient sub-agent execution
  - Preflight code quality verification system

- `/plan-phases` command for creating structured implementation plans
  - Breaks features into context-efficient phases (30-50k tokens each)
  - Whole number phases only (no sub-phases like 1.1, 1.2)
  - Clear acceptance criteria per phase
  - Dependency mapping with execution strategy recommendations
  - Outputs structured markdown to `docs/plans/`

- `/implement-phases` command for orchestrating multi-phase implementation
  - Parses plan documents and extracts phase definitions
  - Analyzes dependencies (explicit and implicit)
  - Determines optimal execution strategy (parallel/sequential/mixed)
  - Executes via Task() sub-agents with coordination directory
  - Aggregates results and provides comprehensive summary

- `/preflight` command for code quality checks
  - Auto-detects configured quality tools across ecosystems (Node.js, Python, .NET, Go, Rust)
  - Runs type checking, linting, formatting checks, and tests
  - Interactive fix mode with user consent
  - Supports `--fix`, `--check-only`, and `--verbose` arguments

- `plan-phases` skill with methodology for context-efficient phase sizing and dependency analysis
- `implement-phases` skill with dependency detection algorithms and execution patterns
- `preflight-checks` skill with comprehensive reference for quality tools across languages

### Changed

#### AI-Accessibility Plugin (v1.2.0)

- **Improved Playwright MCP detection flow** in `/accessibility-audit` command
  - Added "Skip visual testing" option when Playwright MCP tools are unavailable
  - Users can now proceed with code-based analysis without creating `.mcp.json`
  - Better handles cases where Playwright is installed globally via Claude Code `/mcp` command
- **Enhanced Accessibility Audit Skill with Improved Prompt Engineering**
  - Improvements for more accurate and actionable reports
  - Added **Code Context Accuracy** section with explicit guidance on when to include/omit code snippets
    - MUST show code when elements exist but lack attributes (e.g., missing alt, missing labels)
    - MUST omit code context when elements truly don't exist (e.g., no skip link present)
    - Prevents placeholder/guessed code in reports
  - Added **Specificity Requirements** section for precise element identification
    - Location field must enumerate specific elements, not generic descriptions
    - Code Context must show ALL affected elements (or first 3-5 if many)
    - Remediation examples must use actual values from the codebase, not placeholders
  - Enhanced **Severity Assessment Framework** with concrete examples for each level
  - Added clickable WCAG Understanding document links to compliance matrix
  - Standardized finding format with consistent bullet-point structure
  - Improved guidance on text readability with complex backgrounds (gradients, images, patterns)

## [1.5.4] - 2025-01-17

### Fixed

#### AI-Security Plugin (v1.3.2)

- **Fixed `/security-scan-dependencies` to require WebFetch or curl for HTTP header retrieval**
  - Updated command and skill documentation to explicitly prohibit Playwright or MCP browser tools
  - Added critical tool requirement section explaining that HTTP security headers (especially Content-Security-Policy) can ONLY be retrieved via WebFetch or curl
  - Browser automation tools cannot access raw HTTP response headers needed for security header analysis
  - Added "Required Tools" section to `security-dependency-scanning` skill with approved/prohibited tool lists
  - Enhanced scanning methodology with explicit WebFetch/curl usage examples
  - Updated quality assurance checklist to verify correct tool usage
  - Prevents incomplete security scans due to missing HTTP header analysis

## [1.5.3] - 2025-01-04

### Fixed

#### Marketplace

- Updated plugin versions in `marketplace.json` to match the versions in each `plugin.json` manifest

#### AI-Accessibility Plugin (v1.1.1)

- Accessibility scanning command `/accessibility-audit` now properly checks to see if Playwright MCP is installed before proceeding with an accessibility audit

## [1.5.2] - 2025-01-04

### Changed

#### AI-Accessibility Plugin (v1.1.0)

- **Added URL Accessibility Scanning** with optional Playwright MCP integration
  - New "a URL" option in scope selection for scanning live websites
  - Interactive Playwright MCP setup with automatic `.mcp.json` configuration
  - OS detection for Windows vs Linux/Mac Playwright configuration
  - Visual accessibility testing when Playwright MCP is available:
    - Real-time color contrast measurements of rendered elements
    - Visual verification of focus indicators
    - Accessibility tree analysis as perceived by assistive technologies
    - Keyboard navigation testing on live pages
    - Touch target size verification with actual pixel measurements
    - Screenshot-based visual accessibility assessment
  - Enhanced audit reports with screenshot evidence for visual findings
  - Screenshots saved to `/docs/accessibility/screenshots/` directory
- Updated `/accessibility-audit` command to support URL scanning with Question 4 for Playwright MCP preference
- Enhanced `accessibility-auditor` agent with dual analysis approach (codebase vs URL with Playwright)
- Enhanced `accessibility-audit` skill with Playwright MCP expertise and visual testing methodology

#### All Plugins

- **Improved Command Usage Documentation** to prevent erroneous argument passing
  - Added prominent command usage note in README.md clarifying that all commands are invoked without arguments
  - Added explicit "no arguments" instruction to all 13 command files across all plugins
  - Commands now explicitly state they will ignore any passed arguments and prompt interactively for all necessary information
  - Affected plugins:
    - AI-Accessibility (v1.1.0): `/accessibility-audit`
    - AI-Security (v1.3.1): `/security-audit`, `/security-init`, `/security-scan-dependencies`
    - AI-Performance (v1.1.2): `/performance-audit`
    - AI-Git (v1.1.1): `/git-init`, `/git-commit-push`
    - AI-Plugins (v1.2.2): `/plugins-scaffold`
    - AI-ADO (v1.2.2): `/ado-init`, `/ado-create-feature`, `/ado-create-story`, `/ado-create-task`, `/ado-log-story-work`, `/ado-timesheet-report`

## [1.5.1] - 2025-11-01

### Added

#### AI-Security Plugin (v1.3.0)

- `/security-scan-dependencies` command for scanning deployed websites
  - Web dependency security scanning without source code access
  - Interactive URL input and configurable scan scope (libraries, CMS, security headers, or comprehensive)
  - Frontend library detection: jQuery, React, Vue, Angular, Bootstrap, Tailwind, and more via CDN pattern matching
  - CMS platform detection with version identification:
    - Open source: WordPress, Drupal, Joomla
    - Enterprise .NET: Umbraco, Sitecore, Optimizely, Kentico
  - HTTP security headers analysis (CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy)
  - Context7 MCP integration for latest version verification
  - Known CVE identification with CVSS v3.1 severity scoring
  - Timestamped reports with severity-based findings (C-001, H-001, M-001, L-001 format)
  - Hybrid Agent + Skill architecture with `security-dependency-scanner` agent and `security-dependency-scanning` skill
- Use cases: Third-party website assessment, pre-acquisition due diligence, supply chain security analysis

## [1.5.0] - 2025-10-29

### Added

#### AI-Accessibility Plugin (v1.0.0)

- `/accessibility-audit` command with WCAG 2.1/2.2 compliance checking
  - Interactive configuration for WCAG version (2.1/2.2), conformance level (A/AA/AAA), and audit scope
  - Comprehensive pattern detection: semantic HTML, ARIA, keyboard navigation, color contrast, forms, images, screen readers
  - Timestamped reports with severity-based findings, WCAG compliance matrix, and code remediation examples
  - Hybrid Agent + Skill architecture with `accessibility-auditor` agent and `accessibility-auditing` skill

#### Marketplace Documentation

- Added "Note on Audit Plugins" section clarifying audit plugins are developer-focused static code analysis tools
- Emphasizes plugins complement (not replace) runtime testing tools and professional services

### Changed

#### AI-Security Plugin (v1.2.1)

- Standardized audit plugin structure
- Renamed skill from `security-audit` to `security-auditing`
- Reduced command file complexity: 402→80 lines
- Moved comprehensive report templates from command file to SKILL.md file (single source of truth)
- Renamed skill to use 'auditing' suffix

#### AI-Performance Plugin (v1.1.1)

- Standardized audit plugin structure
- Renamed agent from `performance-optimizer` to `performance-auditor`
- Renamed skill from `performance-audit` to `performance-auditing`
- Reduced command file complexity: 471→36 lines
- Moved comprehensive report templates from command file to SKILL.md file (single source of truth)
- Renamed skill to use 'auditing' suffix

## [1.4.1] - 2025-10-24

### Fixed

#### AI-ADO Plugin (v1.2.1)

- **Fixed `/ado-timesheet-report` command**
  - Migrated from non-existent `wit_query` to `wit_my_work_items` MCP tool with client-side filtering
  - Fixed date range filtering to use date-only comparison (prevents time-of-day issues)
  - Fixed day-of-week calculation using platform-specific system commands (PowerShell on Windows, `date` on Mac/Linux)
  - Prevents off-by-one errors in current week date range calculations

### Changed

- Condensed changelog entries across all versions for improved readability while maintaining essential information

## [1.4.0] - 2025-10-23

### Added

#### AI-ADO Plugin (v1.2.0)

- `/ado-timesheet-report` command for generating flexible weekly timesheet reports
  - Flexible task filtering (closed only, worked on only, or both)
  - Multiple date field support (Closed Date or Changed Date)
  - Three grouping modes (by hierarchy, by date, or by date with hierarchy)
  - Three verbosity levels (ID & hours, with titles, or with descriptions)
  - Flexible week definitions (Monday-Sunday or Sunday-Saturday)
  - User filtering (current user or specific team member)
  - Summary statistics and formatted reports with emoji icons

## [1.3.0] - 2025-10-21

### Added

#### AI-ADO Plugin (v1.1.0)

- **AI-Powered Work Item Generation** for `/ado-create-feature`, `/ado-create-story`, and `/ado-create-task` commands
  - AI generates titles, descriptions, persona statements, and acceptance criteria
  - Review and confirmation workflow with override options
  - Analyzes CLAUDE.md for naming conventions and standards
  - Context-aware generation using parent work item details

- `/ado-log-story-work` command for rapid work logging to User Stories
  - Creates tasks with completed hours pre-populated
  - AI-powered or manual task generation
  - Automatic git commit hash detection
  - Optional placeholder task hour subtraction

#### AI-Security Plugin (v1.2.0)

- **Hybrid Agent + Skill Architecture** with `security-audit` skill for optimal context efficiency
  - Progressive disclosure design: metadata loads first, full skill loads only when needed
  - Interactive security audits without consuming context until relevant

#### AI-Performance Plugin (v1.1.0)

- **Hybrid Agent + Skill Architecture** with `performance-audit` skill for optimal context efficiency
  - Progressive disclosure design: metadata loads first, full skill loads only when needed
  - Interactive performance analysis without consuming context until relevant

#### AI-Plugins Plugin (v1.2.0)

- **Plugin Development Skills** for interactive plugin and skill creation
  - New `plugins-scaffold` and `skills-scaffold` skills
  - Auto-loads when creating plugins, manifests, commands, agents, skills, or hooks

#### AI-ADO Plugin (v1.1.0)

- **Azure DevOps Work Items Skill** for MCP-powered work item management
  - New `ado-work-items` skill enforcing proper hierarchy and naming conventions
  - HTML formatting guidance and best practices
  - Auto-loads when using Azure DevOps MCP server tools

### Changed

#### AI-Security Plugin (v1.2.0)

- Converted `security-auditor` agent to lightweight wrapper that loads `security-audit` skill in fresh context

#### AI-Performance Plugin (v1.1.0)

- Converted `performance-optimizer` agent to lightweight wrapper that loads `performance-audit` skill in fresh context

### Fixed

#### AI-ADO Plugin (v1.1.0)

- Fixed `/ado-create-story` to properly set acceptance criteria in dedicated field instead of Description field

## [1.2.0] - 2025-10-20

### Added

#### AI-Git Plugin (v1.1.0)

- `/git-init` command for automated .gitignore generation
  - Intelligent technology detection (Node.js, Python, .NET, Go, Rust, PHP, Ruby, Java, Docker, React/Next.js, Vue, Terraform)
  - Comprehensive pattern generation (80+ patterns based on tech stack)
  - Smart merge strategies with preview and confirmation workflow

#### AI-ADO Plugin (v1.0.0)

- `/ado-init` command for Azure DevOps configuration and MCP server setup
  - Interactive configuration for organization, project, team, area path, and iteration path
  - Automatic CLAUDE.md configuration with work item hierarchy standards
  - Optional `.mcp.json` creation for MCP server integration
  - Cross-platform support with PAT authentication guidance

- `/ado-create-feature` command for creating Feature work items
  - Interactive prompts for title and description with HTML formatting
  - Returns Feature ID with Azure DevOps web link

- `/ado-create-story` command for creating User Story work items
  - Interactive prompts for parent Feature, title, persona statement, acceptance criteria, and story points
  - HTML formatted with Given-When-Then acceptance criteria

- `/ado-create-task` command for creating Task work items
  - Interactive prompts for parent User Story, title, and hour estimate
  - Hour tracking with Original Estimate and Remaining Work fields

### Changed

#### AI-Git Plugin (v1.1.0)

- Renamed `/commit-push` command to `/git-commit-push` for consistency with `/git-init` naming convention

#### AI-Plugins Plugin (v1.1.0)

- Renamed `/scaffold-plugin` command to `/plugins-scaffold` for consistency with plugin naming convention

## [1.1.0] - 2025-10-19

### Added

#### AI-Security Plugin (v1.1.0)

- `/security-init` command for automated security settings initialization
  - Intelligent technology detection with comprehensive file denial patterns (40-60+ based on tech stack)
  - Smart merge strategies with preview and confirmation workflow

### Changed

#### AI-Security Plugin (v1.1.0)

- Enhanced `/security-audit` with pre-audit configuration check recommending `/security-init` for users with fewer than 4 deny rules

## [1.0.1] - 2025-10-17

### Added

#### AI-Plugins Plugin (v1.0.0)

- Initial release with `/scaffold-plugin` command for interactive plugin scaffolding (later renamed to `/plugins-scaffold`)
  - AI-assisted plugin creation with automatic directory structure, metadata, and marketplace registration

## [1.0.0] - 2025-10-17

### Added

#### Marketplace

- Initial release of Claude Code Plugins marketplace with `.claude-plugin/marketplace.json` metadata system
- Support for slash commands, agents, and skills

#### AI-Git Plugin (v1.0.0)

- `/commit-push` command for automated git commit and push (later renamed to `/git-commit-push`)
  - Intelligent commit message generation following repository conventions
  - Clean commit messages without AI attribution

#### AI-Security Plugin (v1.0.0)

- `/security-audit` command with `security-auditor` agent
  - OWASP Top 10 2021 compliance checking and vulnerability detection
  - Timestamped audit reports with risk scoring and remediation guidance

#### AI-Performance Plugin (v1.0.0)

- `/performance-audit` command with `performance-optimizer` agent
  - Performance anti-pattern detection and database optimization recommendations
  - Timestamped audit reports with impact scoring and optimization roadmap

### Documentation

- README.md, CLAUDE.md, individual plugin READMEs, and MIT license

[Unreleased]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.33.0...HEAD
[3.33.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.32.1...v3.33.0
[3.32.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.32.0...v3.32.1
[3.32.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.31.0...v3.32.0
[3.31.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.30.0...v3.31.0
[3.30.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.29.0...v3.30.0
[3.29.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.28.0...v3.29.0
[3.28.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.27.0...v3.28.0
[3.27.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.26.0...v3.27.0
[3.26.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.25.0...v3.26.0
[3.25.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.24.2...v3.25.0
[3.24.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.24.1...v3.24.2
[3.24.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.24.0...v3.24.1
[3.24.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.23.0...v3.24.0
[3.23.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.22.0...v3.23.0
[3.22.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.21.1...v3.22.0
[3.21.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.21.0...v3.21.1
[3.21.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.20.0...v3.21.0
[3.20.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.19.0...v3.20.0
[3.19.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.18.0...v3.19.0
[3.18.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.17.0...v3.18.0
[3.17.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.16.0...v3.17.0
[3.16.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.15.0...v3.16.0
[3.15.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.14.0...v3.15.0
[3.14.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.13.1...v3.14.0
[3.13.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.13.0...v3.13.1
[3.13.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.12.0...v3.13.0
[3.12.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.11.1...v3.12.0
[3.11.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.11.0...v3.11.1
[3.11.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.10.0...v3.11.0
[3.10.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.9.1...v3.10.0
[3.9.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.9.0...v3.9.1
[3.9.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.8.0...v3.9.0
[3.8.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.7.1...v3.8.0
[3.7.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.7.0...v3.7.1
[3.7.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.6.0...v3.7.0
[3.6.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.5.0...v3.6.0
[3.5.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.4.1...v3.5.0
[3.4.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.4.0...v3.4.1
[3.4.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.3.0...v3.4.0
[3.3.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.2.3...v3.3.0
[3.2.3]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.2.2...v3.2.3
[3.2.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.2.1...v3.2.2
[3.2.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.2.0...v3.2.1
[3.2.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.0.1...v3.1.0
[3.0.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v3.0.0...v3.0.1
[3.0.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.12.0...v3.0.0
[2.12.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.11.3...v2.12.0
[2.11.3]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.11.2...v2.11.3
[2.11.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.11.1...v2.11.2
[2.11.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.11.0...v2.11.1
[2.11.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.10.0...v2.11.0
[2.10.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.9.0...v2.10.0
[2.9.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.8.1...v2.9.0
[2.8.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.8.0...v2.8.1
[2.8.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.7.1...v2.8.0
[2.7.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.7.0...v2.7.1
[2.7.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.6.0...v2.7.0
[2.6.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.5.0...v2.6.0
[2.5.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.4.3...v2.5.0
[2.4.3]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.4.2...v2.4.3
[2.4.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.4.1...v2.4.2
[2.4.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.4.0...v2.4.1
[2.4.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.3.4...v2.4.0
[2.2.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.2.1...v2.2.2
[2.2.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.2.0...v2.2.1
[2.2.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.0.1...v2.1.0
[2.0.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.9.1...v2.0.0
[1.9.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.9.0...v1.9.1
[1.9.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.7.1...v1.8.0
[1.7.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.7.0...v1.7.1
[1.7.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.6.3...v1.7.0
[1.6.3]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.6.2...v1.6.3
[1.6.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.6.1...v1.6.2
[1.6.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.6.0...v1.6.1
[1.6.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.5.4...v1.6.0
[1.5.4]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.5.3...v1.5.4
[1.5.3]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.5.2...v1.5.3
[1.5.2]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.5.1...v1.5.2
[1.5.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.4.1...v1.5.0
[1.4.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/charlesjones-dev/ai-agent-plugins/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/charlesjones-dev/ai-agent-plugins/releases/tag/v1.0.0
