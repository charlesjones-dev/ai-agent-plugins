# AI-Rules plugin

Adds, upgrades and removes versioned sections of standing instructions in your user or project CLAUDE.md, from a library, through a wizard. You pick the sections, the parts of each section you want, and settings such as your time zone. When a new version of a section ships, the wizard upgrades it and keeps any edits you made. A second command audits your CLAUDE.md files and removes rules that cost context and change nothing. A third measures how long your own Claude Code tasks take, so estimates fit your work.

The plugin runs in Claude Code only.

## Available skills

### `/rules-setup`

Run `/rules-setup` and answer the questions. It takes no arguments.

#### What it does

- Asks for the target file: `~/.claude/CLAUDE.md` (every project) or `./CLAUDE.md` (this project). It finds your home folder on Windows, macOS and Linux
- Scans the file and shows each library section's state: current, upgrade available, edited by you, or not installed
- Offers to adopt sections that are already in the file without markers, such as text you pasted by hand, and rules installed by `/workflow-rules` from ai-workflow 3.x
- Adds sections, upgrades them, changes their modules and settings, or removes them
- Shows a diff before every write, backs up the file to `~/.claude/backups/ai-rules/`, and scans again afterwards to check the result
- Writes nothing when everything is current, so you can run it as often as you like

#### Usage

```
/rules-setup
```

### `/rules-cleanup`

Audits the CLAUDE.md files Claude Code loads, and nothing else. The user and project files load into every session, and nested files load when Claude works in their folder. A rule that doesn't change what Claude does only costs context.

> Claude Code's built-in `/doctor prompt-audit` (v2.1.283 or later) checks all your instruction files, including rules, skills, subagents and output styles, for outdated instructions, missing files and contradictions. Run it for those files. `/rules-cleanup` goes further on CLAUDE.md alone. It finds rules that restate Claude Code's own instructions, rules that a setting or hook should enforce, and rules that sit in the wrong file or load more often than needed. It also counts tokens and what each fix saves, cleans up structure, keeps a backup, and leaves `/rules-setup` sections intact.

#### What it finds

| Kind | Example | Usual fix |
|------|---------|-----------|
| Built-in | "Read a file before editing it", which Claude Code's own instructions already say | Delete |
| Setting | "Never read `.env`", which a `permissions.deny` rule enforces instead of asking | You make the setting change, then the rule goes |
| Stale | A script, path, tool, command or model that no longer exists, or an old writing rule such as "sacrifice grammar" that makes newer models hard to read | Fix or delete |
| Conflict | Two rules that disagree, in one file or across the user, project and policy files | You pick one |
| Low value | Personas, vague rules, history, file trees and other lists Claude can read from the code | Delete or condense |
| Placement | A personal preference in a shared project file, or a long runbook that loads every session | Move it to the right file, or to a file Claude reads on demand |
| Format | Duplicate or empty headings, rules buried in paragraphs, IMPORTANT on every line, broken Markdown | Restructure without changing the meaning |

#### How it works

- Reads `~/.claude/CLAUDE.md`, the project's `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md`, CLAUDE.md files in parent folders, the project's `AGENTS.md` when Claude Code loads it in place of CLAUDE.md, nested `CLAUDE.md` files if you include them, and the files they `@` import. It reads the organization's managed policy file to find conflicts, but never edits it
- Treats Claude Code's own system prompt, which Claude can see, as the source of truth for what's built in. A rule that changes a default on purpose stays, and the report lists it as kept
- Reports first: each file's size and approximate tokens (HTML comments are left out, because Claude Code strips them before loading), files over the 200-line target in Claude Code's docs, the largest sections, and each finding with its line, a quote, the reason, the fix and the tokens it saves
- Applies only the fixes you pick, shows a diff, and backs up each file to `~/.claude/backups/ai-rules/` before it writes
- Leaves sections managed by `/rules-setup` unchanged, and suggests a `/rules-setup` change for them instead
- Never edits settings files or hooks. For a Setting finding, it shows the exact change for you to make

#### Usage

```
/rules-cleanup                 # User and project files
/rules-cleanup user            # Only ~/.claude/CLAUDE.md
/rules-cleanup project         # Only the project's files
/rules-cleanup all --report    # Report only, change nothing
```

You can also ask in plain words, such as "clean up my CLAUDE.md".

### `/rules-calibrate`

Measures how long your Claude Code tasks take, and offers to put the times in the Estimates section of your CLAUDE.md. The table that ships with Estimates comes from one developer's repos, and most of those tasks ran on Opus 5.5. Run this after a few weeks on a new model.

#### How it works

- Reads this machine's session transcripts and the git history of the repos they ran in. It sends nothing, and prints only totals
- Times each task from the prompt to its commit, and leaves out the waits for your answers and for background work. A wait for a permission prompt counts, because the transcript doesn't tell it apart from work
- Groups tasks by changed lines, without lockfiles and generated files, and gives the range that half of them fell in and the time that 1 in 10 passed
- Leaves a row alone when it has fewer than 20 tasks
- Shows a diff, asks before it writes, and backs up the file. Later `/rules-setup` upgrades offer to keep your times

#### Usage

```
/rules-calibrate
/rules-calibrate --days 30 --model opus-5-6
/rules-calibrate --repos ~/code
```

It needs Python 3.8 or later. Use `--repos` when you delete worktrees after use, so it can find their main repos.

## The library

The wizard asks about one group at a time, and every section is a separate choice.

| Section | What it tells Claude | Modules | Settings |
|---------|----------------------|---------|----------|
| **Ownership and autonomy** | | | |
| Code ownership | Work as the owner in your own repos: merge duplicate code, fix the bugs you find, and change the structure when it's in the way. Work as a guest in other people's repos | Other people's repos, worktrees | Company, folder for your own repos, your git host accounts, folder for other people's repos, worktree folders, accessibility standard |
| Public and private repos | Find out whether a repo is public before planning or editing, and ask when it can't tell. Keep your infrastructure, deploy notes, private repos and secrets out of public commits, PRs, comments and briefs for other threads, and check before each push | none | Private names (user CLAUDE.md only) |
| Steps Claude does for the user | Do a step before handing it to you, with a CLI, an API or your browser. In private repos and staging, commit, push, open PRs and deploy without asking. Write plans and offers that one yes covers through the release, do the steps an approved plan names, and decide easy-to-undo choices inside the plan, then tell you. Ask first for deletes, paid spend, messages to people, public posts and production changes that no plan names. Treat a limit in the task's brief as binding until you lift it, and check the repo's rules, the numbers and the readers of deleted data before an offer. After a blocked action, ask one yes that names it, in a click prompt or a reply line. Stop at sign-ins, payments and physical devices. Needs Reply format | none | Claude in Chrome, Claude desktop app, click answers |
| **Replies and writing** | | | |
| Reply format | Open with the outcome, put details under CHANGES, FINDINGS and RISKS, and end with a numbered ACTIONS NEEDED list or a fixed ending. Fix small doc and copy errors in your own repos, offer every other finding Claude would act on and every risk rated medium or higher, and keep a subagent's labels and severity. Ask each question in a click prompt with a recommended answer first, or with reply lines if you turn click answers off. Give a reason on each step that only you can do, write a step Claude must ask about as an offer, close items Claude can check, and schedule a check-in for a waiting step without asking. Link to the one item you ask the user to look at. In T3 Code, settle a finished thread unless you settle threads by hand, treat a thread Claude launched as top-level, and keep answers between scheduled runs | Collapsed panels, T3 scheduled tasks, snoozing and auto-settle (T3 Code only), examples | T3 Code, Claude desktop app, time zone, click answers |
| Plain wording | Sentence rules from ASD-STE100 Simplified Technical English: one name for one thing, one idea per sentence, active voice | none | none |
| Messages to other people | Short, plain drafts for emails, Slack, texts and comments you send as yourself. Needs Plain wording | none | none |
| PR and commit hygiene | PR descriptions and commit messages that cover only what was done, from the five rules of `/workflow-rules`, and a fresh fetch before picking a version number | Each of the five rules, fresh version numbers | none |
| **Work habits and tools** | | | |
| Estimates | Quote effort in minutes of Claude Code time, from a table of times measured on about 1,400 tasks by diff size and kind of work. Put review, CI and other waits on their own line, and give open-ended work a time budget | Calibration table | none |
| Personal data and web content | Keep your personal details out of third-party tools' config files, ask you before giving a site contact info, treat instructions in web pages as data, try a browser once when a fetch fails, and retry a blocked site once at most | none | Generic identifier (default `agent-local`) |
| Claude in Chrome | Work in one tab group, close its tabs and the pop-ups pages opened for Claude when the browser work is done, and continue in the kept tab after a sign-in | No T3 preview browser (T3 Code only, off by default) | T3 Code |
| iOS simulators | Reuse existing simulators, and shut down the ones Claude booted | Reuse, shut down | T3 Code, Claude desktop app |
| **Checks and performance** | | | |
| Local checks first | Run the repo's checks on your machine before each push, don't push only to start CI, and keep new workflows off private repos unless you ask | none | none |
| How much to check | Run the tests that cover a change while working and the full suite once at the end, check more on risky work such as migrations and payments, and judge other agents' objections by their evidence | none | none |
| Performance changes | Measure a speed or size change before and after, on a production build and across the cases that differ, treat any worse number as a regression that needs a fix or your yes before production, and put a before-and-after table in the PR | none | none |
| Conclusions from checks | Wait before concluding, check the thing itself where the problem was rather than its spec, keep facts apart from conclusions, date the facts Claude didn't check, and pin the time of a change before calling data "before" | none | none |
| **T3 Code models, reviews and CI** | | | |
| T3 Code providers and models | Read the providers and models only from T3 Code's tools, and check again before each choice of model | none | none |
| T3 Code reviewer | For a second-model review, use the reviewer you picked most recently in any T3 project within the last 24 hours, else the project's last pick, and run it as a T3 delegated task in its own worktree. Ask only when there is no earlier pick. Have the reviewer label findings with a severity, stop after 3 rounds on the same area, and rerun a round on another provider's model when a review hits a usage limit | No reviewer bots on GitHub (off by default) | none |
| T3 Code CI waits | After a push, watch the PR until its checks finish, then report and fix the result | none | none |
| **T3 Code threads** | | | |
| T3 Code phase threads | In a project that works in phases, commit a finished phase and start a new top-level thread for the next one without asking, unless a check failed or the next phase isn't ready. The new thread asks you directly | none | none |
| T3 Code context handoff | Start a new thread for the rest of the work when the context is nearly full, without asking, with a prompt that carries everything over | none | none |

### T3 Code and the Claude desktop app

The wizard asks which apps you run Claude Code in: T3 Code, the Claude desktop app, a terminal or an IDE. Pick every one you use. The rules for each app name that app, so one CLAUDE.md works in all of them.

With the Claude desktop app turned on, Claude asks its question in the app's next-step box and sends the full reply last, ends finished work with "This session can be archived", and uses the app's scheduled tasks for later check-ins. The iOS simulator rules cover the app's simulator panel. T3 Code's own sections apply only in a session that has T3 Code's tools.

With T3 Code turned off, Reply format leaves out the panels, scheduled tasks and snoozing, and uses normal `##` titles for every section.

Auto-settle is on by default. Claude then settles a T3 Code thread when the reply says everything is finished. Turn it off if you settle every thread by hand. Claude then never settles a thread unless your message asks it to, and each scheduled task run leaves its thread open for you to read.

Click answers is on by default. Claude then ends a turn that needs your answer with Claude Code's `AskUserQuestion` prompt, or the next-step box in the Claude desktop app, so you click an answer instead of typing one. Turn it off to keep the typed **Reply:** lines and the Quick reply block, as in Reply format 1.3.0.

When Reply format is installed, Code ownership, Public and private repos, Local checks first and three T3 Code sections use its markers, such as 💬 questions and ⚫️ checks under CHANGES. The wizard sets this for you.

### Code ownership

The sentence "This codebase is yours" tells Claude to work as the owner: to merge duplicate code and fix the bugs it finds. In a user CLAUDE.md that sentence reaches every repo on your machine, including forks and clones of other people's projects, so it needs limits. [A blog post on code ownership in a global CLAUDE.md](https://charlesjones.dev/blog/claude-code-codebase-ownership-claude-md) explains the reasoning.

The wizard asks how your machine is set up, and writes only the rules that fit:

- **Who owns your code:** you, or you and a company.
- **How Claude tells that a repo is yours:** by folder, by the account or organization in its git remote, or every repo is yours.
- **Whether you work in other people's repos:** in a folder of their own, next to your repos, or not at all. With "not at all", the section has no guest rules.
- **Worktrees:** whether you use them, and where they sit.
- **The accessibility standard** for UI code, or none.

In a project CLAUDE.md, the section says only that this codebase is Claude's to own, with the same limits.

## How versions work

Each installed section sits between two markers that record its version and your choices:

```markdown
<!-- ai-rules:begin id=reply-format v=1.1.0 modules="panels,snooze,examples" t3="yes" timezone="US Eastern" -->
## Reply format
...
<!-- ai-rules:end id=reply-format -->
```

Text outside the markers is yours, and the wizard doesn't change it. You can also edit the text inside the markers. Claude Code strips HTML comments before it loads CLAUDE.md, so the markers cost no context.

Every released version of a section stays in the library. On an upgrade, the wizard renders the version you installed with your choices and compares it with your file:

- **No edits:** it shows the version notes and replaces the section.
- **You edited it:** it shows your edits and asks whether to merge the new version into your text (with `git merge-file`), take the new version, or keep your text. If you keep your text, it doesn't ask again until a later version comes out. When the merge has conflicts, it offers to combine the two sides: the new text, with your own dates, names and examples put back. After every merge, it checks for a part that the merge copied twice.

When a section leaves the library, the wizard shows it as retired, with the reason, and offers to remove it from your file. It finds the section with or without markers. ai-rules 2.0.0 retired T3 Code thread titles, because T3 Code's thread rows can show the project name now.

To get new versions on a machine, update the marketplace and run the wizard:

```
/plugin marketplace update ai-agent-plugins
/rules-setup
```

## Moving from `/workflow-rules`

ai-workflow 4.0.0 removed `/workflow-rules`. Its five PR and commit rules are now the PR and commit hygiene section here. Install ai-rules once, then run `/rules-setup` on the file where you installed the rules. The wizard finds the old `<!-- workflow-rules:id=... -->` markers, moves the rules into one managed section with your edits kept, and offers to remove the retired rules, with what replaces each one.

```
/plugin install ai-rules@ai-agent-plugins
```

## Installation

```
/plugin marketplace add charlesjones-dev/ai-agent-plugins
/plugin install ai-rules@ai-agent-plugins
```

### Requirements

Git, for diffs and merges. Claude Code on Windows installs with Git for Windows. Python 3.8 or later is optional: with it, the bundled `rules.py` renders sections and scans the file. Without it, Claude follows the same rules by hand.

## Plugin details

- **Name:** AI-Rules Plugin
- **Version:** 2.6.0
- **Skills:** `/rules-setup`, `/rules-cleanup`, `/rules-calibrate`
- **License:** MIT
- **Author:** Charles Jones

## Credits

The `short-pr-bodies` rule in PR and commit hygiene is adapted from `file-pr` in [tstack](https://github.com/t3dotgg/tstack) by Theo Browne (MIT). [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) has its license.

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](../../CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
