---
name: rules-setup
description: "A wizard that adds, upgrades, changes and removes versioned sections of standing instructions in CLAUDE.md, picked from a shared library: code ownership, public and private repos, steps Claude does for the user, reply format, plain wording, messages to other people, PR and commit hygiene, estimates, personal data, Claude in Chrome, iOS simulators, local checks, how much to check, performance changes, conclusions from checks and six sections for T3 Code. Sections that matter only for some work are installed as skills that Claude loads when it needs them. Shows what the file costs in each session, and merges new versions into sections you edited."
disable-model-invocation: true
---

# Rules Setup

You manage sections of standing instructions in a CLAUDE.md file. Each section comes from the library in this skill's folder, has a version, and can have optional **modules** (parts the user turns on or off) and **options** (values such as a time zone). Installed sections sit between markers that record the version and the user's choices, so you can upgrade them later without losing the user's edits.

A section has one of two **load modes**, set by `load` in the catalog:

- **Always** (no `load` value): the block sits in CLAUDE.md, so every session pays for it.
- **On demand** (`"load": "on-demand"`): the block sits in a small skill of its own, `skills/ai-rules-<id>/SKILL.md`, next to the CLAUDE.md. Claude loads it only for the work that `when` names. One block in CLAUDE.md, the **index** (`id=on-demand-rules`), lists these skills and says when to load each one. `rules.py index` writes it. Never edit it by hand.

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
2. **Python.** Try `python3 --version`, then `python --version`, then `py -3 --version`. Use the first that prints `Python 3.8` or later. On Windows, `python` can be a stub that opens the Microsoft Store and prints nothing, so skip any command that doesn't print a version. If Python is found, use `${CLAUDE_SKILL_DIR}/scripts/rules.py` for rendering and status. If not, work in **manual mode**: follow [Rendering](#rendering) and [Status by hand](#status-by-hand) yourself. In manual mode, put every section in CLAUDE.md, change nothing in `skills/ai-rules-*`, and tell the user that on-demand sections need Python.
3. **Git.** Check `git --version`. You use `git diff --no-index` for previews and `git merge-file` for upgrades of edited sections. Claude Code on Windows installs with Git for Windows, so git is normally there. Without git, compare and merge the text yourself, and show the diff as plain text.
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

### Step 3: Scan the file

Run `<python> "${CLAUDE_SKILL_DIR}/scripts/rules.py" status "<path>"`, or follow [Status by hand](#status-by-hand). It also reads the on-demand skills in `skills_folder`, which is `~/.claude/skills` for the user file and `.claude/skills` in the project for a project file. The JSON has:

- `size`: the lines, words and characters of CLAUDE.md that load in every session, without HTML comments. `library_words` is the part that ai-rules manages, and `on_demand_words` is what sits in skills instead. `limits` holds the budget, and `over` names each limit the file is past.
- `movable`: on-demand sections that still sit in CLAUDE.md, with their words. A block with `load="always"` isn't listed, because the user chose to keep it there.
- `index`: the state of the list in CLAUDE.md. `current` is right, `outdated` doesn't match the installed skills, and `missing` means that skills exist without a list. It is empty when there are no on-demand sections.
- `blocks`: each installed section, with the `file` it sits in, its `words` and its `state`:
  - `current`: matches the library's current version.
  - `edited`: the user changed the text. It is on the current version.
  - `upgrade`: a newer version exists, and the text is unchanged.
  - `edited-upgrade`: a newer version exists, and the user changed the text.
  - `kept`: the user chose to keep their text over the newest version. The block won't be offered for upgrade again until a later version comes out.
  - `newer`: the file was written by a newer version of this plugin. Leave the block alone, and tell the user to run `/plugin marketplace update ai-agent-plugins` and update ai-rules on this machine.
  - `retired`: the section was removed from the library. `reason` says why. [Step 4](#step-4-offer-to-adopt-or-remove-existing-text) offers to remove it.
  - `unknown`: the library has no section with this ID, for the same reason as `newer`, or because the section was removed before the library kept a retired list. Offer only Remove for it.
  - `duplicate` or `broken`: a marker problem.
- For upgradable blocks, `changes` (the notes for each version after the installed one), `new_modules` (modules added since then), `new_options` (options added since then that the block has no value for) and `dropped_modules` (modules the block has on that the current version no longer has, with `moved_to` when another section took them over).
- `unmanaged`: library sections whose heading is in the file without markers, such as sections pasted by hand, with the lines each one covers (`line` to `end_line`).
- `retired`: headings of sections removed from the library that sit in the file without markers, with the lines each one covers and the `reason`.
- `legacy`: markers left by `/workflow-rules`, the ai-workflow skill this one replaces. Retired rules carry their replacement.
- `available`: sections not in the file at all.
- `problems`: marker errors.

Show the user a short status table: each section's title, installed version, current version, state and load mode, plus a line for unmanaged sections, retired sections and legacy rules. Under it, say in one or two lines what the file costs: its lines, words and characters, how many of the words ai-rules manages, and how many load only on demand. Claude Code's docs suggest under 200 lines for each file, and Claude Code warns about a file from 40,000 characters on in a 200K context window. When `over` isn't empty, say which limit the file is past. When the user's own text is the larger part, suggest `/rules-cleanup`. If `problems` is not empty, list them and stop. Tell the user to fix the markers by hand, or to delete the broken block, then run `/rules-setup` again. Never guess where a broken block ends.

### Step 4: Offer to adopt or remove existing text

If any block is `retired`, or `retired` is not empty, ask first:

- Question: "These sections were removed from the library. Remove them from this file?" (multi-select)
  - Header: "Retired"
  - Options: one per section, with its title from the catalog's `retired` list as the label (recommended) and its `reason` as the description. Split as in [AskUserQuestion limits](#askuserquestion-limits).

Remove each section the user picks: a block from its begin marker through its end marker, and unmarked text from `line` through `end_line`. Collapse the blank lines around the gap to one. Leave each section the user didn't pick exactly as it is. Then [Preview and write](#preview-and-write), and scan again.

If `unmanaged` or `legacy` is not empty, ask before the main menu:

- Question: "<N> sections in this file match the library but have no markers. Bring them under management so they can be upgraded later?"
  - Header: "Adopt"
  - Options: "Yes, adopt them (recommended)" / "Not now"

On yes, run [Adopt](#adopt), then scan again before the menu.

If `movable` is not empty, and the target isn't in manual mode, ask before the main menu:

- Question: "<N> sections in this file matter only for some work. Move them to skills that Claude loads when it needs them? That takes <words> words out of every session."
  - Header: "On demand"
  - Options: "Move all <N> (recommended)" / "Pick sections" / "Keep them in CLAUDE.md" / "Not now"

Then run [Move sections](#move-sections). For each section the user keeps in CLAUDE.md, add `load="always"` to its begin marker, so the question doesn't come up again. "Not now" changes nothing.

If `index` is `outdated` or `missing`, fix it with the next write, and tell the user.

### Step 5: Main menu

Build the options from the scan, in this order, and leave out any that has nothing to act on:

- "Upgrade <N> sections (recommended)": blocks in state `upgrade` or `edited-upgrade`
- "Add sections": something is in `available`
- "Change modules or options": at least one block is `current`, `edited`, `upgrade`, `edited-upgrade` or `kept`
- "Remove sections": at least one block exists
- "Done": always, as the last option

A question holds 4 options, and "Done" must be one of them. When all four actions apply, which happens whenever "Upgrade" and "Add" both do, show one option "Change or remove sections" in place of "Change modules or options" and "Remove sections". The menu is then "Upgrade <N> sections (recommended)", "Add sections", "Change or remove sections" and "Done". If the user picks "Change or remove sections", ask "Change or remove?" (Header: "Sections") with "Change modules or options" and "Remove sections", then run that flow.

If only "Done" would be left, say "Everything is current. Nothing to change." and stop.

Ask "What would you like to do?" (Header: "Rules setup"). After a flow finishes and the file is written, show the menu again from a fresh scan, until the user picks "Done".

### Add

1. Ask which sections to add, with one multi-select question per catalog group (`groups` in the catalog, used as the header), listing only sections in `available`. Each option's label is the section title, and its description is the section `summary`. Every section is a separate choice, so never add a whole group because the user picked one section in it. In the questions for the `t3-agents` and `t3` groups, say that these sections need T3 Code.
2. If a picked section has `requires` that are neither installed nor picked, such as Messages to other people, which needs Plain wording, ask whether to add the required section too. Recommend yes.
3. Run [Choose modules and options](#choose-modules-and-options) for the picked sections.
4. If a picked section is on-demand, say in one line that it goes into a skill, and that the user can keep it in CLAUDE.md instead through Change. Don't ask.
5. Render each section at its current version: `render <id> --modules a,b --set key=value ... --markers` for a block in CLAUDE.md, and `--skill` in place of `--markers` for an on-demand section. `--skill` prints the whole SKILL.md.
6. Place each block as described in [Building the new file](#building-the-new-file), then [Preview and write](#preview-and-write).

### Upgrade

1. If more than one block can upgrade, ask "Upgrade all <N> sections (recommended)" / "Pick sections". With "Pick sections", ask a multi-select question of those blocks.
2. For each block, show its version notes from `changes`, one line per version, such as `reply-format 1.0.0 → 1.1.0: Adds a rule for long-running PR watches.`
3. If `new_modules` is not empty, ask whether to turn each one on. Recommend the catalog default, unless the user's edited text already makes the choice. For example, recommend Reply format's Auto-settle off when the user's text says that Claude never settles a thread. For each option in `new_options`, use the value another installed section already stores for the same option, such as `t3`. If no section stores one, ask for it as in [Choose modules and options](#choose-modules-and-options). Leave out a new module whose `requires` option is off.
   For each entry in `dropped_modules` with a `moved_to` section that isn't installed, offer to add that section, with the same modules on and the shared options copied over, and recommend yes. Otherwise the upgrade would drop rules that the user had on. Name dropped modules without a `moved_to` in the version notes.
4. For a block in state `upgrade`, render the current version with the stored modules and options plus the new choices, and replace the whole block, markers included. Keep the block in the file it sits in, and keep `load="always"` with `--keep-loaded`. For a block in a skill, replace the whole SKILL.md with the `--skill` output.
5. For a block in state `edited-upgrade`, go to [Edited sections](#edited-sections).
6. Then [Preview and write](#preview-and-write).

### Change modules or options

1. Ask which installed sections to change (multi-select, grouped as in Add).
2. Ask the questions from [Choose modules and options](#choose-modules-and-options) again, with the stored values as the recommended answers.
3. If a shared option changed, such as `t3`, `desktop` or `clicks`, also change it in every other installed section that stores it, even one the user didn't pick, so the sections don't contradict each other. Tell the user which sections this adds.
4. If nothing changed for a section, skip it.
5. A change always renders the section at the library's current version. If the block is on an older version, tell the user that the change also upgrades it, and show the version notes.
6. If the block's state is `current` or `upgrade`, replace it with the new rendering. If it is `edited`, `edited-upgrade` or `kept`, go to [Edited sections](#edited-sections), with the new choices as "theirs".
7. Then [Preview and write](#preview-and-write).

The same flow moves an on-demand section between CLAUDE.md and its skill. When an installed section is on-demand, ask where it should load: "When needed (recommended)" / "In every session". Then run [Move sections](#move-sections).

### Move sections

- **To a skill:** take the block out of CLAUDE.md, and put it in `<skills_folder>/ai-rules-<id>/SKILL.md` under the frontmatter that `render <id> --skill` prints. Move the text exactly as it is, with the user's edits and its installed version. Drop `load="always"`. Upgrade it in the same run only if the user asked for the upgrade.
- **To CLAUDE.md:** put the block back in catalog order with `load="always"` in its begin marker, and delete its skill folder.
- Never overwrite a skill folder that has no ai-rules markers. Stop, and tell the user its path.
- In a project, run `git check-ignore -q .claude/skills` first. If Git ignores that folder, a teammate who clones the project gets the index without the skills. Say so, and recommend keeping the sections in CLAUDE.md.

### Remove

1. Ask which installed sections to remove (multi-select, grouped as in Add). Ask about `retired` and `unknown` blocks in a question of their own, because they belong to no group, and a group's question can already hold 4 sections.
2. If a remaining section `requires` one being removed, warn the user and ask whether to remove both or keep the required one.
   If Reply format is being removed, also re-render each remaining section that stores `reply-format="yes"` with that option set to no, as in [Change modules or options](#change-modules-or-options), so its text no longer points to parts of that section.
3. Delete each block from its begin marker through its end marker. Collapse the blank lines around the gap to one. For a section in a skill, delete its `ai-rules-<id>` folder, after a check that it holds nothing but the SKILL.md.
4. Then [Preview and write](#preview-and-write).

### Adopt

For each entry in `unmanaged`:

1. Take the text from `line` through `end_line` in the scan. That runs from the heading up to the next `#` or `##` heading, the next marker or the end of the file, and it ignores headings inside fenced code blocks, such as the sample replies in Reply format. In manual mode, find the same range yourself, and skip lines inside ``` or ~~~ fences.
2. Work out which modules the text has, from the subsection headings and content each module adds in the current template, and which option values it uses, such as the time zone it names.
3. Render the current version with those choices, and show `git diff --no-index` between the rendering and the user's text.
4. Ask:
   - Question: "How should I adopt <section title>?"
   - Options:
     - "Keep my text (recommended)": wrap the user's text, exactly as it is, in markers for the current version with the modules and options you found. It will show as `edited`, and later upgrades merge new versions into it.
     - "Use the library text": replace it with the rendering, in markers.
     - "Skip": leave it as it is.

For `legacy` markers from `/workflow-rules`:

1. Retired rules: ask a multi-select question "These rules were retired from /workflow-rules. Remove them?", with each rule's replacement as its description. Recommend removing all of them. If the user keeps one, leave its block and markers untouched.
2. Library rules (not retired): their IDs are the modules of the `pr-hygiene` section. Build one `pr-hygiene` block at the position of the first legacy rule. Use the `## PR and Commit Hygiene` heading, then each rule block's text in its current order, with its `<!-- workflow-rules:id=... -->` and `<!-- /workflow-rules:id=... -->` lines removed. The begin marker gets the current version, and `modules` lists the IDs found. If the text matches the rendering, it shows as `current`. Otherwise it shows as `edited`.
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

### Edited sections

Use this when a block's text differs from what its stored version and choices render, and a new rendering must replace it.

1. In the scratch folder, write three files:
   - `base.md`: the block's installed version rendered with its stored modules and options.
   - `mine.md`: the block's current text, between the markers.
   - `new.md`: the new rendering, at the new version and with the new choices.
2. Show the user's edits in a few lines (`git diff --no-index base.md mine.md`), and the version notes.
3. Ask:
   - Question: "You edited <section title>. How should I apply the new version?"
   - Options:
     - "Merge it into my text (recommended)": run `git merge-file -p --diff3 mine.md base.md new.md` and use its output. `--diff3` shows the installed version's text in each conflict too, between `|||||||` and `=======`. Exit code 0 means a clean merge, and 1 to 127 is the number of conflicts. Any other exit code, such as 255 for a missing file, is an error: don't use the output, report the error and stop.
     - "Use the new version": replace the text with `new.md`. The user's edits are lost, but the backup keeps them.
     - "Keep my text": leave the text as it is. On an upgrade, keep `v=` at the installed version and add `skip="<current version>"` to the begin marker. On a change, ask again, because keeping the text would ignore the new choices.
   When the new version is a major one, such as Reply format 3.0.0, most of the text is new and a merge would bring the old text back. Recommend "Use the new version" instead. First list the user's own details that it would drop, and ask which ones to add back.
4. If the merge has conflicts, resolve each one. A conflict can span many lines, so "Keep mine" can drop new rules, and "Use the new text" can drop the user's own details. The user's own details are what the user's side has and the installed version's side doesn't, such as dates, names, paths, examples and rules the user wrote. Text that the user's side shares with the installed version is old library text, which the new version may have replaced on purpose. A line that the installed version has and the user's side doesn't is a line the user deleted. Prepare a combined text first: take the new side, put back the user's own details, and leave out each line the user deleted that the new side still has unchanged. Where the two sides contradict each other, don't combine that part. Ask about it on its own. A line one side deleted and the other side changed is such a contradiction.
   - Show each conflict with the user's side and the new side, and the combined text. Ask "Combine them (recommended)" / "Keep mine" / "Use the new text", and let the user type the text through "Other".
   - A conflict that is only a contradiction has no combined text. Leave out "Combine them", and ask "Keep mine" / "Use the new text", with "Other". When one side deleted a line that the other side changed, also show the installed version's line, so the user can see what was deleted.
   - When a section has more than 3 conflicts that can be combined, first ask "Combine all <N> (recommended)" / "Pick for each conflict". Show the combined text of each one before you ask. Still ask about each contradiction on its own.
   - Never write conflict markers (`<<<<<<<`, `|||||||`, `=======`, `>>>>>>>`) into the target file.
5. Check the merged text, also after a clean merge. The user's text and the new version can each add the same part at a different place. `git merge-file` then keeps both copies, and it can still exit 0.
   - Look for a heading that appears twice, and for a line that appears more than once. Skip blank lines and lines inside fenced code blocks. Skip a line that `mine.md` or `new.md` already repeats.
   - For each repeat, keep the copy from `new.md`, and move only the user's own details (what `mine.md` has and `base.md` doesn't) from the other copy into it. Ask the user instead when the two copies contradict each other, or when the user chose "Keep mine" or typed the text for that part in step 4. Otherwise delete the other copy, and tell the user what you removed.
   - Check that every date, name, path and example that `mine.md` has and `base.md` doesn't is still in the merged text, unless the user chose "Use the new text" or typed the text for it in step 4. Don't check or put back text that `mine.md` shares with `base.md`, because the new version may have changed it on purpose.
6. The merged block gets a begin marker with the new version and choices. It will show as `edited`, which is correct.

### Building the new file

- Change only the blocks the flow touches, plus the adopted text and legacy markers in Adopt. Keep every other line of the file exactly as it is.
- Place a new block in catalog order among the managed blocks: just before the first managed block whose section comes later in the catalog. If there is none, place it just after the last managed block. If the file has no managed blocks, place it at the end of the file.
- Leave exactly one blank line between a block and the text around it.
- When a run adds, moves or removes an on-demand section, write the index again: `index "<path>" --sections <every on-demand section that will be installed>`. It replaces the old index block, or goes just before the first managed block. With no on-demand sections left, remove the block.
- A begin marker looks like this, with modules in catalog order and options in catalog order:

  ```markdown
  <!-- ai-rules:begin id=reply-format v=3.0.0 modules="panels,auto-settle" t3="yes" timezone="US Eastern" clicks="yes" desktop="no" -->
  ## Reply format
  ...
  <!-- ai-rules:end id=reply-format -->
  ```

  `rules.py render --markers` writes this form. The section's `##` heading is inside the markers. Everything outside the markers belongs to the user.

### Preview and write

1. Write the whole proposed file to `<scratch>/proposed.md`, and each new or changed skill to `<scratch>/skills/ai-rules-<id>/SKILL.md`.
2. Show `git diff --no-index -- "<target>" "<scratch>/proposed.md"`. If the diff is long, show the summary (`--stat`) and the hunks for sections you rendered, and say that unchanged library text is left out. Do the same for each skill that changes, and list every file that will be added, changed or deleted. Say what CLAUDE.md costs before and after, from `status` on both.
3. Ask "Write these changes to `<target>`?" with "Yes, write them" and "Cancel". When skills change too, say so in the question.
4. On yes, back up the current file first: copy it to `<home>/.claude/backups/ai-rules/<name>-<YYYYMMDD-HHMMSS>.md`, where `<name>` is `user-CLAUDE` for the user file and `<project folder>-CLAUDE` for a project file. Back up each skill that will be changed or deleted to the same folder, as `<name>-ai-rules-<id>-<YYYYMMDD-HHMMSS>.md`. Create the folder if needed. Skip a backup only when the file didn't exist.
5. Write the skills first, then the target, then delete the skill folders that a move or a removal left behind. If a write fails, stop, and say which files changed.
6. Scan again. Each block you touched must now show `current`, or `edited` when the user kept or merged edits, or `kept`. The `index` must be `current` or empty, and `problems` must be empty. If not, say what is wrong, and tell the user where the backup is.
7. Report in one or two sentences: the target, what was added, upgraded, changed, moved, adopted or removed, the size before and after, and the backup path. If the user copies this CLAUDE.md to another machine, tell them to copy the `ai-rules-*` folders in `skills_folder` with it. Then mention that the sections load in every new Claude Code session that reads this file, and that `/rules-setup` shows new versions after `/plugin marketplace update ai-agent-plugins`.

## Rendering

Rendering turns a template into section text. `rules.py render` does this. In manual mode, follow these rules exactly, so that the result matches what the script would produce:

1. Templates use Mustache-style tags. `{{#name}}...{{/name}}` keeps its content when `name` is on. `{{^name}}...{{/name}}` keeps its content when `name` is off. `{{name}}` is replaced by the option's value. Sections can nest.
2. A name is **on** when it is a module in the block's `modules` list, or an option whose value is `yes` or any other text. An option with the value `no`, `false`, `off` or `0`, or an empty value, is off.
3. A module whose `requires` lists an option that is off is treated as off, even if the user picked it.
4. A line that holds nothing but one section tag (`{{#x}}`, `{{^x}}` or `{{/x}}`) is removed along with its line break.
5. After that, strip trailing spaces from every line, reduce every run of two or more blank lines to one, and remove blank lines at the start and end. The result ends with one line break.

## Status by hand

Without Python, work out each block's state yourself:

1. Find each `<!-- ai-rules:begin ... -->` line and its `<!-- ai-rules:end id=<same id> -->` line. Read `id`, `v`, `modules`, any `skip` and the option attributes.
2. Render the block's installed version with its stored modules and options. A module or option whose `since` in the catalog is later than the installed version doesn't exist in that version, so the block has no value for it.
3. Compare the rendering with the text between the markers, ignoring line endings, trailing spaces and blank lines. If git is available, use `git diff --no-index --ignore-all-space --ignore-blank-lines --ignore-cr-at-eol`. Any remaining difference means edited.
4. A block whose `id` is in the catalog's `retired` list is `retired`. For any other block, compare `v` with the section's `current` in the catalog to decide between `current`, `edited`, `upgrade`, `edited-upgrade`, `kept` (a `skip` at or above `current`) and `newer` (`v` above `current`).
5. Look for library headings (`heading` in the catalog's sections and in its `retired` list) outside markers, and for `<!-- workflow-rules:id=... -->` markers. Ignore anything inside fenced code blocks, including markers.

## Rules

- Never write the target file without showing the diff and getting a yes.
- Never change text outside the markers, except in Adopt and when removing a block.
- Never put an `@` import in the index or in place of a section. An import loads in every session, so it saves nothing.
- Never edit or remove a block in state `newer`.
- Never invent sections, modules or options that aren't in the catalog. The library is the only source of what can be installed.
- Never auto-create `~/.claude/CLAUDE.md` without asking.

---

The `short-pr-bodies` rule in the `pr-hygiene` section is adapted from `file-pr` in [tstack](https://github.com/t3dotgg/tstack) by Theo Browne (MIT). See [THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md).
