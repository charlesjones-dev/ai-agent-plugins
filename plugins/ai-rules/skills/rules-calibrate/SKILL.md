---
name: rules-calibrate
description: "Measures how long Claude Code tasks take on this machine, from its session transcripts and git history, and offers to put the times in the Estimates section that /rules-setup installed. Runs locally and prints only totals."
argument-hint: "[--days N] [--model TEXT] [--repos FOLDER ...]"
disable-model-invocation: true
---

# Rules Calibrate

The Estimates section that `/rules-setup` installs ships with times measured on someone else's work. You replace them with times measured on this user's own work, so estimates fit their repos, their checks and their model.

## Instructions

### Step 1: Measure

The text typed after the command holds the arguments: `$ARGUMENTS`. It may be empty. Accept only the three options below, and ignore anything else.

| Argument | Sets | Default |
|----------|------|---------|
| `--days N` | How far back to look | 60 |
| `--model TEXT` | Counts only tasks run mostly on a model whose ID holds the text, such as `opus-5-6` | Every model |
| `--repos FOLDER ...` | Folders to search for more repos | Only the repos that the sessions ran in |

Find Python: try `python3 --version`, then `python --version`, then `py -3 --version`, and use the first that prints 3.8 or later. Without Python, say that this command needs it, and stop.

Run `<python> "${CLAUDE_SKILL_DIR}/scripts/measure_times.py" --json` with the user's options. Quote each value. It can take a few minutes on a long history. The script reads local transcripts and runs `git log`, sends nothing, and prints only totals. Don't open the transcripts yourself.

If it finds no tasks, say so, suggest more days or `--repos`, and stop. Commits made in worktrees that were since deleted are found only through their main repo, so suggest `--repos` with the folder that holds the user's repos when the count looks low.

### Step 2: Show the result

Show a table with each row's tasks, typical range (`low` to `high`, half of the tasks) and slow time (1 in 10 took longer). Mark a row with `few: true` as too small to use, because it has fewer than 20 tasks. Give the number of tasks by model, and say when most of them ran on a model other than the one the user works with now.

Say what the times mean: from the prompt to the finished commit, with the repo's own checks, without waits for the user or for background work. A wait for a permission prompt can't be told apart from work, so it counts.

### Step 3: Offer to update the Estimates section

Look for `<!-- ai-rules:begin id=estimates` in `~/.claude/skills/ai-rules-estimates/SKILL.md` and `.claude/skills/ai-rules-project-estimates/SKILL.md`, where current versions of `/rules-setup` put it, and in `~/.claude/CLAUDE.md` and `./CLAUDE.md`. Continue only when a block is at version 1.1.0 or later and has the calibration table. Otherwise tell the user to run `/rules-setup` to add or upgrade Estimates, then to run this command again, and stop.

Ask with AskUserQuestion: "Put these times in the Estimates section of `<path>`?" with "Yes, update it" and "No, only show them". When more than one file has the section, name each file as an option.

On yes, change only these parts, inside the markers:

- The typical and slow times of each Code and Docs row that has 20 tasks or more. Leave the other rows as they are.
- The sentence that says where the times come from: the number of tasks and repos, the months, and "on this machine". When some Code or Docs rows kept their old times, say which.
- The sentence that says which model most tasks ran on. When most of them ran on the model the user works with now, delete the advice that corrects for a different model.

Never put a repo name, path or project name in the text. Show the diff first and ask before you write. Back up the file to `~/.claude/backups/ai-rules/`, write it, and read the section again to check it.

Tell the user that `/rules-setup` now shows Estimates as edited, and that an upgrade offers to keep or merge these times.
