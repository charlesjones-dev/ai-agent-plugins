---
name: rules-setup
description: "A wizard that adds, upgrades, changes and removes versioned sections of standing instructions in CLAUDE.md, picked from a shared library: code ownership, public and private repos, steps Claude does for the user, reply format, plain wording, messages to other people, PR and commit hygiene, estimates, personal data, Claude in Chrome, iOS simulators, local checks, how much to check, performance changes, conclusions from checks and six sections for T3 Code. Sections that matter only for some work are installed as skills that Claude loads when it needs them. Shows what the file costs in each session, and merges new versions into sections you edited."
disable-model-invocation: true
---

# Rules Setup

You manage sections of standing instructions in a CLAUDE.md file. Each section comes from the library in this skill's folder, has a version, and can have optional **modules** (parts the user turns on or off) and **options** (values such as a time zone). Installed sections sit between markers that record the version and the user's choices, so you can upgrade them later without losing the user's edits.

A section has one of two **load modes**, set by `load` in the catalog:

- **Always** (no `load` value): the block sits in CLAUDE.md, so every session pays for it.
- **On demand** (`"load": "on-demand"`): the block sits in a small skill of its own next to the CLAUDE.md, `skills/ai-rules-<id>/SKILL.md` for the user file and `.claude/skills/ai-rules-project-<id>/SKILL.md` in a project. Claude loads it only for the work that `when` names. One block in CLAUDE.md (`id=on-demand-rules`) lists these skills and says when to load each one. The script writes it.

**Two scripts do the file work.** `rules.py` reads and renders. `stage.py` changes a copy, the **stage**, and writes it in one step at the end. Never move, merge, write or back up these files with your own shell commands, and never edit a block, a marker or the list by hand.

## Instructions

**CRITICAL**: This command takes no arguments. If the user typed anything after it, ignore it and gather all input with AskUserQuestion as described below.

Keep messages short. If the user cancels at any step, say "No changes made." and stop.

### AskUserQuestion limits

Every question has 2 to 4 options, and one call holds up to 4 questions. The user can always type their own answer through "Other".

- Split a list longer than 4 into questions of 2 to 4 options each, in catalog order. Balance the split, so 5 becomes 3 + 2, never 4 + 1.
- A list of one becomes a yes/no question.
- A fixed option, such as "Done", "Cancel" or "Skip", counts toward the 4. Never leave it out to make room. Combine or split the other options instead.
- A multi-select question can't preselect options. Add "(recommended)" to the label of each option that is on by default.

### Step 1: Find the tools

1. **The library.** `${CLAUDE_SKILL_DIR}/library/catalog.json` lists every section, its current version, every released version with a one-line note, its modules and its options. Each released version of a section is a template at `${CLAUDE_SKILL_DIR}/library/<section-id>/<version>.md`.
2. **Python.** Try `python3 --version`, then `python --version`, then `py -3 --version`. Use the first that prints `Python 3.8` or later. On Windows, `python` can be a stub that opens the Microsoft Store and prints nothing, so skip any command that doesn't print a version. Below, `<rules>` is `<python> "${CLAUDE_SKILL_DIR}/scripts/rules.py"`, and `<stage>` is the same for `stage.py`. Without Python, follow [references/manual-mode.md](references/manual-mode.md) in place of both scripts.
3. **Git.** `stage.py` uses `git merge-file`. Claude Code on Windows installs with Git for Windows, so git is normally there. Without it, say that upgrades of edited sections need git.
4. **A scratch folder.** Use your scratchpad directory if you have one. Otherwise make a temporary folder (`mktemp -d` in Bash, `New-Item -ItemType Directory (Join-Path $env:TEMP "rules-setup-<timestamp>")` in PowerShell). Write every intermediate file there, never next to the target file.

### Step 2: Pick the target file

Ask:

- Question: "Which CLAUDE.md should I set up?"
  - Header: "Target"
  - Options:
    - "User CLAUDE.md (recommended)": `~/.claude/CLAUDE.md`, loaded in every project
    - "Project CLAUDE.md": `./CLAUDE.md`, loaded in this project for everyone who clones it

Resolve the home folder with the first of these that returns a path: `echo "$HOME"` (macOS, Linux, WSL, Git Bash), `$env:USERPROFILE` (PowerShell), `echo %USERPROFILE%` (cmd). Forward slashes work in file paths on Windows.

If the file doesn't exist, ask "No CLAUDE.md at `<path>`. Create it?" with "Yes, create it" and "Cancel". On yes, treat it as empty.

### Step 3: Make the stage and scan it

Run `<stage> start "<path>" --out "<scratch>/stage"`. It copies the CLAUDE.md and its ai-rules skills to the stage and prints a scan as JSON. If it refuses, show its message and stop. The JSON has:

- `size`: the lines, words and characters that load in every session, without HTML comments, the words that ai-rules manages, and each limit the file is `over`.
- `blocks`: each installed section, with its version, file, words and `state`: `current`, `edited` (current version, changed by the user), `upgrade`, `edited-upgrade`, `kept` (the user chose to skip this version), `newer` (written by a newer plugin: leave it alone, and tell the user to update ai-rules on this machine), `retired`, `unknown` (offer only Remove), and `duplicate` or `broken`. A block with `rename_to` is a project skill that a personal skill of the same name would hide. [Update everything](#update-everything) gives it its own name.
- For blocks that can upgrade: `changes`, `new_modules`, `new_options`, and `dropped_modules` with `moved_to` when another section took them over.
- `movable`: on-demand sections that still sit in CLAUDE.md. A block with `load="always"` isn't listed, because the user keeps it there on purpose.
- `outdated_mentions`: the user's own lines that quote a heading the library no longer has.
- `unmanaged`, `retired` and `legacy`: text in the file without markers, sections that left the library, and rules from `/workflow-rules`.
- `available`: sections not installed. `problems`: marker errors.

Then tell the user, in this order and nothing more:

1. One line on the size: lines, words and characters, and how many of those words ai-rules manages. Claude Code's docs suggest under 200 lines, and Claude Code warns from 40,000 characters in a 200K context window. When the user's own text is the larger part, suggest `/rules-cleanup`.
2. A table of only the sections that need something: title, installed and current version, and what would happen, such as "upgrade", "upgrade, you edited it" or "move to a skill". Say how many others are up to date. Don't list them.

If `problems` is not empty, list them and stop. Tell the user to fix the markers by hand, or to delete the broken block, then run `/rules-setup` again. Never guess where a broken block ends.

If the target is a project file, and the user's own CLAUDE.md has the same sections, say in one line that both load in this project.

### Step 4: Offer to adopt or remove existing text

If any block is `retired`, or `retired` is not empty, ask first:

- Question: "These sections were removed from the library. Remove them from this file?" (multi-select)
  - Header: "Retired"
  - Options: one per section, with its title as the label (recommended) and its `reason` as the description. Split as in [AskUserQuestion limits](#askuserquestion-limits).

Remove a picked block with `<stage> remove`. Remove unmarked text from the stage's `CLAUDE.md`, from `line` through `end_line`.

If `unmanaged` or `legacy` is not empty, ask "<N> sections in this file match the library but have no markers. Bring them under management so they can be upgraded later?" (Header: "Adopt") with "Yes, adopt them (recommended)" and "Not now". On yes, run [Adopt](#adopt).

These changes stay on the stage. They're written together with the rest.

### Step 5: Main menu

Build the options from the scan, in this order, and leave out any that has nothing to act on:

- "Update everything (recommended)": a block can upgrade, `movable` is not empty, or a block has `rename_to`. In its description, give both counts, such as "Upgrade 11 sections, and move 9 to skills that load only when needed".
- "Add sections": something is in `available`
- "Change or remove sections": at least one block exists
- "Done": always, as the last option

If only "Done" would be left, say "Everything is current. Nothing to change." and stop.

Ask "What would you like to do?" (Header: "Rules setup"). For "Change or remove sections", ask which of the two, then run that flow. Each flow ends with [Preview and write](#preview-and-write). After a write, make a new stage, and show the menu again only when something is left to update. Otherwise finish.

### Update everything

The user should answer as few questions as possible: one call before the merge, one after it, and the final yes.

**1. Before the merge.** Ask, in one call, only what applies:

- When `movable` is not empty: "<N> sections matter only for some work. Move them to skills that Claude loads when it needs them? That takes <words> words out of every session." (Header: "On demand") with "Move all <N> (recommended)", "Pick sections", "Keep them in CLAUDE.md" and "Not now".
- For each option in `new_options`: use the value another installed section stores for the same option. If none stores one, ask for it as in [Choose modules and options](#choose-modules-and-options).
- For each `dropped_modules` entry whose `moved_to` section isn't installed: "Add the <title> section, so this file keeps the rules that leave <old section>?" (recommended: yes). Copy the modules and options that both sections share. Don't ask about those.
- For each new module: whether to turn it on. Recommend the catalog default, unless the user's edited text already makes the choice.

Then run `<stage> move <stage folder> --all`, or the picked ones, and `<stage> pin` for each section the user keeps in CLAUDE.md. "Not now" does neither. In a project, run `git check-ignore -q .claude/skills` first. If Git ignores that folder, teammates get the list without the skills. Say so, and recommend keeping the sections in CLAUDE.md.

**2. Work out each upgrade.** Run `<stage> prepare <stage folder> --set <option>=<value> ...`. It changes nothing. `your_edits` shows only what the user changed: `{+their words+}` and `[-library words they took out-]`. Everything else on such a line is library text, so never call it theirs. For each section, `how` says what to do:

- `new`: the user didn't edit it. Take the new text. Don't ask.
- `merge`: the user's edits and the new text merge cleanly, in `merged.md`.
- `conflicts`: both sides touched the same lines. Resolve them in `merged.md` as in [Conflicts](#conflicts).
- `rewritten`: most of the old text is gone, so a merge would bring it back, whatever the version number says. Take the new text, and add the user's own details to it.

**3. Show and ask.** Tell the user briefly:

- What changes, one line per section, from their version straight to the newest. Put sections that share the same small change on one line.
- For `merge` and `conflicts`: what they had changed in each section, in a few words, and the combined text of each conflict, with their details in bold.
- For each `rewritten` section: the details of theirs that the new text doesn't have, in groups, such as accounts, tools, names, dates and rules of their own. List every rule or exception they wrote. Losing one silently is the worst thing this wizard can do.

Then ask, in one call:

- For all `merge` and `conflicts` sections together: "You edited <N> sections that combine with the new version. How should I apply it?" with "Combine all <N> (recommended)", "Ask for each one", "Use the new version" and "Keep my text". Ask about a contradiction on its own.
- For each `rewritten` section that has such details: "<Title> is mostly new. Which of your details should I add back?" (multi-select), with one option per group, "(recommended)" on the ones that change what Claude does, and "None of them" as the last option. Say in the question that typing "keep my text" skips the upgrade.

**4. Put the answers on the stage.** Use `<stage> put <stage folder> <id> --set ...` for the library's text. For a combined text, write the finished section to a file in the scratch folder, and pass it with `--body`. `put` keeps the stored modules and options. Use `<stage> keep` for "Keep my text", and `put` for each section added in step 1.

**5. Outdated mentions.** Run `<stage> check`. For each entry in `outdated_mentions`, prepare a corrected line. This is the user's own text, so ask: "These lines of yours name parts that no longer exist. Correct them?", with the old and the new line. On yes, change only those lines in the stage's `CLAUDE.md`.

Then [Preview and write](#preview-and-write).

### Conflicts

`merged.md` marks each conflict with the user's side, the installed version after `|||||||`, and the new side after `=======`.

- The user's own details are what their side has and the installed version doesn't: dates, names, paths, accounts, examples and rules they wrote. Take the new side, put those back, and leave out a line that the user had deleted and the new side still has unchanged.
- Where the two sides contradict each other, don't combine. Ask "Keep mine" / "Use the new text", and show both. A line that one side deleted and the other side changed is a contradiction too.
- Check the whole text afterwards, also after a clean merge. A merge can keep the same part twice when each side added it in a different place. Keep the new copy, with the user's details in it.
- `put` refuses text that still has conflict markers.

### Add

1. Ask which sections to add, with one multi-select question per catalog group (`groups` in the catalog, used as the header), listing only sections in `available`. Each option's label is the section title, and its description is the section `summary`. Every section is a separate choice, so never add a whole group because the user picked one section in it. In the questions for the `t3-agents` and `t3` groups, say that these sections need T3 Code.
2. If a picked section has `requires` that are neither installed nor picked, ask whether to add the required section too. Recommend yes.
3. Run [Choose modules and options](#choose-modules-and-options) for the picked sections.
4. Run `<stage> put <stage folder> <id> --modules a,b --set key=value ...` for each. An on-demand section goes into a skill. Say so in one line, and add `--keep-loaded` only when the user asks for it in CLAUDE.md.
5. [Preview and write](#preview-and-write).

### Change modules or options

1. Ask which installed sections to change (multi-select, grouped as in Add).
2. Ask the questions from [Choose modules and options](#choose-modules-and-options) again, with the stored values as the recommended answers. For an on-demand section, also ask where it should load: "When needed (recommended)" (`<stage> move`) or "In every session" (`<stage> pin`).
3. If a shared option changed, such as `t3`, `desktop` or `clicks`, also change it in every other installed section that stores it, so the sections don't contradict each other. Tell the user which sections this adds.
4. A change always uses the library's current version. If the block is on an older version, say that the change also upgrades it. If the user edited the block, treat it as in [Update everything](#update-everything), steps 2 to 4. For an edited block that is already current, write the block's text to a file, apply the new choice to it, and pass it with `--body`.
5. Run `<stage> put` for each section that changed, then [Preview and write](#preview-and-write).

### Remove

1. Ask which installed sections to remove (multi-select, grouped as in Add). Ask about `retired` and `unknown` blocks in a question of their own.
2. If a remaining section `requires` one being removed, warn the user and ask whether to remove both or keep the required one. If Reply format is being removed, also set `reply-format` to no with `<stage> put` in each remaining section that stores it.
3. Run `<stage> remove <stage folder> <id> ...`, then [Preview and write](#preview-and-write).

### Adopt

For each entry in `unmanaged`:

1. Take the text from `line` through `end_line` in the scan. That runs from the heading up to the next `#` or `##` heading, the next marker or the end of the file, and it ignores headings inside fenced code blocks, such as the sample replies in Reply format.
2. Work out which modules the text has, from the subsection headings and content each module adds in the current template, and which option values it uses, such as the time zone it names.
3. Render the current version with those choices (`<rules> render <id> --modules a,b --set key=value ...`), and tell the user in a few words how their text differs.
4. Ask:
   - Question: "How should I adopt <section title>?"
   - Options:
     - "Keep my text (recommended)": their text goes under management exactly as it is. It shows as `edited`, and later upgrades combine new versions with it.
     - "Use the library text": the library's text replaces it.
     - "Skip": leave it as it is.
5. For the first two answers, write the user's text to a file, and take those lines out of the stage's `CLAUDE.md`. Then run `<stage> put <stage folder> <id> --modules a,b --set key=value ...`, with `--body <file>` for their own text.

For `legacy` markers from `/workflow-rules`:

1. Retired rules: ask a multi-select question "These rules were retired from /workflow-rules. Remove them?", with each rule's replacement as its description. Recommend removing all of them. If the user keeps one, leave its block and markers untouched.
2. Library rules (not retired): their IDs are the modules of the `pr-hygiene` section. Write one body file: the `## PR and Commit Hygiene` heading, then each rule's text in its current order, without its `<!-- workflow-rules:id=... -->` and `<!-- /workflow-rules:id=... -->` lines. Take those rules out of the stage's `CLAUDE.md`, and run `<stage> put <stage folder> pr-hygiene --modules <the IDs found> --body <file>`.
3. Delete the old `## PR and Commit Hygiene` heading. Also delete any other heading the move left with nothing under it, such as `## Scope Discipline` or `## Communication Style` from older versions.

Then [Preview and write](#preview-and-write) once for everything adopted.

### Choose modules and options

For each section, in catalog order:

- **Options shared between sections**, such as `t3`, `desktop` and `clicks`, are asked once and stored in every section that has them. In Add, when an installed section already stores a shared option, reuse that value instead of asking again.
- **`t3` and `desktop`** (yes/no each): ask about both in one multi-select question, "Which apps do you run Claude Code in?" (Header: "Apps"), with these options:
  - "T3 Code": the app that renders collapsed panels and runs scheduled tasks and thread snoozing. Sets `t3` to yes.
  - "Claude desktop app": its Code tab, where questions go in a next-step box. Sets `desktop` to yes.
  - "Terminal or IDE": sets neither, and changes nothing when picked with the others.

  Say in the question to pick every app the user works in. The rules for each app name that app, so T3 Code and the desktop app can both be on in one CLAUDE.md. Add "(recommended)" to the app this session runs in, and to each one a stored value already has on. Tools whose names start with `mcp__t3-code__` mean T3 Code, and tools whose names start with `mcp__ccd_` mean the Claude desktop app. A session shows only the app it runs in, so never set the other one to no without asking. An app the user doesn't pick is set to no. If a picked section has only one of the two options, still ask the whole question, and store the values it has. In an upgrade that adds `desktop`, keep the stored `t3` and ask a yes/no question about the Claude desktop app only.
- **`timezone`** (text): detect the system time zone. On macOS run `readlink /etc/localtime` (the part after `zoneinfo/`). On Linux run `timedatectl show -p Timezone --value`, or read `/etc/timezone`. On Windows run `powershell -NoProfile -Command "(Get-TimeZone).Id"`. Turn it into a short name people say, such as "US Eastern" for `America/New_York` or `Eastern Standard Time`, "US Pacific", "UK time" or "Central European". Offer that name (recommended) and "UTC".
- **`reply-format`** (yes/no): don't ask. Set it to yes when Reply format is installed in the target file or picked in this run, and to no otherwise. It lets a section refer to parts of the reply, such as ACTIONS NEEDED.
- **`auto-settle`** (yes/no, T3 scheduled tasks and snoozing): don't ask. Set it to yes when the Reply format block has its `auto-settle` module on, and to no otherwise.
- **`clicks`** (yes/no, Reply format and Steps Claude does for the user): recommend yes. Ask "Do you want to answer Claude's questions with clicks?", and say in the description that with yes, Claude ends a turn that needs your answer with a click prompt (`AskUserQuestion`, or the next-step box in the Claude desktop app), and with no, Claude leaves the questions in the reply for you to type an answer.
- **`chrome`** (yes/no): recommend yes if this session has tools whose names start with `mcp__claude-in-chrome__`. Otherwise recommend no. Ask "Do you use Claude in Chrome?", and say in the description that Claude in Chrome is the browser extension that lets Claude work in your own browser, with your sign-ins.
- **`private-names`** (text, Public and private repos): ask only for the user CLAUDE.md. Offer "None (recommended)" and let the user type names through "Other", such as server names, deploy tools and private repos. In a project CLAUDE.md, don't ask, and leave it empty: that file is often committed, and in a public repo the names would become public. If the user wants names there, tell them to put the names in the user CLAUDE.md or in `CLAUDE.local.md` instead.
- **Code ownership**: don't ask for its options and modules one by one. Follow [Code ownership questions](#code-ownership-questions).
- **Other options**: offer the catalog default (recommended), and let the user type a value through "Other". An option whose default is `""` may stay empty, and an empty option turns off the text that uses it. Values can't contain a double quote.
- When you pass a value to `rules.py`, quote it for the shell, such as `--set 'company=Acme LLC'`. Never put a value inside double quotes or backticks on the command line, because the shell could run part of it.
- **Modules**: list only modules whose `requires` options are on. For example, with `t3` set to no, Reply format offers no modules. Never offer a module that has an `until` before the current version. Ask a multi-select question per section with each module's title and summary, and mark the defaults "(recommended)". A section with more than 4 modules gets "All <N> (recommended)" / "Pick" first, then the split questions. A section with one module gets a yes/no question.
- Put up to 4 questions in each AskUserQuestion call.

### Code ownership questions

The Code ownership section tells Claude where it works as the owner and where it works as a guest. Its options depend on each other, so ask about the user's setup, then set the options and modules from the answers. In Change, mark the stored answers "(recommended)". In Adopt, read the answers from the user's text instead of asking.

**A project CLAUDE.md.** The file loads only in this repo, so skip questions 2 and 3 and the worktrees question. Leave `own-folder`, `accounts`, `guest-folder` and `worktree-folder` empty, and turn `guest` and `worktrees` off. The section then says that this codebase is Claude's to own. First run `git remote -v`. If the repo has an `upstream` remote, or its `origin` belongs to someone else, tell the user that this looks like someone else's repo, and ask whether to go on.

**The user CLAUDE.md.** Ask these four questions in one call:

1. "Who owns the code in your own repos?" (Header: "Owner")
   - "Only me"
   - "Me and my company": you type the company's name next
2. "How can Claude tell that a repo is yours?" (Header: "Your repos")
   - "By folder": your own repos sit in one folder, away from other people's repos
   - "By git remote": a repo is yours when its remote is under your account or your organization
   - "Every repo is mine": you never work in someone else's repo on this machine
3. "Do you work in other people's repos, such as clones and forks?" (Header: "Other repos")
   - "No"
   - "Yes, in their own folder": they sit in one folder, away from your own repos
   - "Yes, next to my own repos": Claude reads the git remote to tell them apart
4. "Which accessibility standard should Claude hold UI code to?" (Header: "Accessibility")
   - "WCAG 2.2 level AA (recommended)"
   - "None"

Then ask only for the values those answers need. Put them in one call where you can:

- **`company`**: for "Me and my company", ask for the company's name as the user writes it. For "Only me", leave it empty.
- **`own-folder`**: for "By folder", ask which folder. Offer up to three folders that exist: the folder that holds this project's main repo (the first line of `git worktree list`), and any of `~/code`, `~/dev`, `~/Developer`, `~/git`, `~/projects`, `~/repos`, `~/src`, `~/Source` and `~/workspace`. The user can type another one.
- **`accounts`**: for "By git remote", and for "Yes, next to my own repos", ask which accounts and organizations on the git host are the user's. Offer the owner in this project's `origin` URL (`git remote get-url origin`) if it has one. Store the answer as plain words, such as `sam-lee and acme-inc on GitHub`.
- **`guest-folder`**: for "Yes, in their own folder", ask which folder.
- **`a11y`**: the standard's name, or empty for "None".
- **Worktrees**: ask "Do you use git worktrees?" Recommend yes if this session has `mcp__t3-code__` tools, if `git worktree list` prints more than one line, or if `~/.t3/worktrees` or this project's `.claude/worktrees` exists. On yes, turn on the `worktrees` module. Set `worktree-folder` to the worktree folders you found or the user names, and leave it empty when there is no fixed folder.

Set the rest from the answers:

| Answer | Options and modules |
|--------|---------------------|
| "By folder" | `own-folder` is set |
| "By git remote" | `accounts` is set, `own-folder` is empty |
| "Every repo is mine" | `own-folder` and `accounts` are empty |
| Other repos: "No" | `guest` is off, `guest-folder` is empty |
| Other repos: "Yes, in their own folder" | `guest` is on, `guest-folder` is set |
| Other repos: "Yes, next to my own repos" | `guest` is on, `guest-folder` is empty, `accounts` is set |

- "Every repo is mine" with "Yes, next to my own repos" can't both hold, because Claude then has no way to tell the repos apart. Treat it as "By git remote", and tell the user.
- Write a folder the way the user types it, with `~` for the home folder and forward slashes. Join several folders with "and", such as `~/code/worktrees and ~/.t3/worktrees`.
- Before the preview, tell the user in one or two sentences what the section will say: which repos Claude treats as its own, and which as someone else's.

### Preview and write

1. Run `<stage> check <stage folder>`. If `problems` is not empty, fix them on the stage, or stop. If `your_own_text_changed` lists anything but adopted text, corrections and removals that the user approved, undo it.
2. Show the user, in a few lines: the size before and after, what happens to each section, their own details that were kept or added back, and the files that will be added, changed and deleted. Show the diff of their own lines. Say that library text is left out, and give the path of the full diff (`diff`).
3. Ask "Write these changes to `<target>`?" with "Yes, write them" and "Cancel". When skills change too, say so in the question.
4. On yes, run `<stage> apply <stage folder>`. It checks everything again, backs up each file it replaces to `~/.claude/backups/ai-rules/`, writes the skills and then the CLAUDE.md, scans the result, and deletes the stage. If anything fails, it puts every file back and says why. Then tell the user that nothing changed. Don't try to finish the write by hand.
5. Report in two or three sentences: what was updated, added, moved or removed, the size before and after, and where the backups are. Mention that new Claude Code sessions use it. If the user copies this CLAUDE.md to another machine, tell them to copy the `ai-rules-*` folders in `skills_folder` with it. Say once that `/rules-setup` shows new versions after `/plugin marketplace update ai-agent-plugins`.

## Rules

- Never write the target file without a preview and a yes, and write it only with `stage.py apply`.
- Never change text outside the markers, except in Adopt, for retired text and for a corrected mention, each after a yes.
- Never put an `@` import in the index or in place of a section. An import loads in every session, so it saves nothing.
- Never edit or remove a block in state `newer`.
- Never invent sections, modules or options that aren't in the catalog. The library is the only source of what can be installed.
- Never auto-create `~/.claude/CLAUDE.md` without asking.

---

The `short-pr-bodies` rule in the `pr-hygiene` section is adapted from `file-pr` in [tstack](https://github.com/t3dotgg/tstack) by Theo Browne (MIT). See [THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md).
