# Without Python

Use this only when no Python 3.8 or later is found. Do by hand what `rules.py` and `stage.py` would do, with these limits:

- Put every section in CLAUDE.md. Change nothing in `skills/ai-rules-*`, and leave out the list of on-demand rules. Tell the user that on-demand sections need Python.
- For an edited section, write `base.md` (the installed version, rendered), `mine.md` (the text between the markers) and `new.md` to the scratch folder. Run `git merge-file -p --diff3 mine.md base.md new.md` for the merged text. Exit code 0 is a clean merge, 1 to 127 is the number of conflicts, and anything else is an error.
- Place a new block in catalog order among the managed blocks, or at the end of the file. Leave one blank line around it. Keep every other line of the file as it is.
- Write the proposed file to the scratch folder first. Show `git diff --no-index`, ask, copy the current file to `~/.claude/backups/ai-rules/<name>-<YYYYMMDD-HHMMSS>.md`, then write.
- A begin marker looks like this, with modules and options in catalog order:

  ```markdown
  <!-- ai-rules:begin id=reply-format v=3.0.0 modules="panels,auto-settle" t3="yes" timezone="US Eastern" clicks="yes" desktop="no" -->
  ## Reply format
  ...
  <!-- ai-rules:end id=reply-format -->
  ```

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
