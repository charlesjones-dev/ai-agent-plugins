#!/usr/bin/env python3
"""Check the structure of ai-compliance's /compliance-legal-audit skill.

Run from the repository root:

    python3 scripts/test-legal-audit.py

The skill is plugins/ai-compliance/skills/compliance-legal-audit: SKILL.md plus topic
modules in references/. The agent loads only the modules a repo triggers, so the files
must stay short, every module must be reachable from SKILL.md, and every law fact must
point to a dated record in references/sources.md.

The cases cover size budgets (lines and words for SKILL.md, each module, each check
section and the frontmatter description), links (every file in references/ is linked
from SKILL.md, and every relative link resolves), source IDs (every `(S: id)` has a
record, and every record is used), and the record fields (status, how it was checked,
an ISO date and an https URL).

Exits 1 and lists every failure. Standard library only.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "plugins" / "ai-compliance" / "skills" / "compliance-legal-audit"
REFS = SKILL_DIR / "references"

SKILL_MAX_LINES = 180
SKILL_MAX_WORDS = 3300
DESCRIPTION_MAX_CHARS = 1024
MODULE_MAX_LINES = 140
MODULE_MAX_WORDS = 2000
CHECKLIST_MAX_LINES = 100
CHECKLIST_MAX_WORDS = 800
CHECK_MAX_WORDS = 650
STATUSES = {"in force", "upcoming", "pending", "stayed", "platform rule", "guidance"}
HOW = {"primary", "mirror", "secondary"}
SOURCE_REF = re.compile(r"\(S: ([a-z0-9-]+(?:, [a-z0-9-]+)*)\)")
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
CHECK_HEADING = re.compile(r"^## ([A-Z]\d+)\. ", re.M)

failures = []


def fail(message):
    failures.append(message)


def words(text):
    return len(text.split())


def check_skill():
    text = (SKILL_DIR / "SKILL.md").read_text()
    lines = text.count("\n")
    if lines > SKILL_MAX_LINES:
        fail(f"SKILL.md has {lines} lines, over {SKILL_MAX_LINES}")
    if words(text) > SKILL_MAX_WORDS:
        fail(f"SKILL.md has {words(text)} words, over {SKILL_MAX_WORDS}")
    name = re.search(r"^name: (.+)$", text, re.M)
    if not name or name.group(1).strip() != SKILL_DIR.name:
        fail("SKILL.md frontmatter name doesn't match its folder")
    description = re.search(r"^description: (.+)$", text, re.M)
    if not description:
        fail("SKILL.md has no description")
    elif len(description.group(1)) > DESCRIPTION_MAX_CHARS:
        fail(f"description has {len(description.group(1))} characters, over {DESCRIPTION_MAX_CHARS}")
    if (SKILL_DIR / "checks.md").exists():
        fail("checks.md is back; the checks live in references/")
    linked = {Path(m).name for m in LINK.findall(text) if m.startswith("references/")}
    for module in sorted(REFS.glob("*.md")):
        if module.name not in linked:
            fail(f"SKILL.md doesn't link references/{module.name}")
    return text


def check_links(path, text):
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (path.parent / target).resolve().exists():
            fail(f"{path.relative_to(ROOT)} links to {target}, which doesn't exist")


def check_modules():
    texts = {}
    for module in sorted(REFS.glob("*.md")):
        text = module.read_text()
        texts[module] = text
        if module.name == "sources.md":
            continue
        max_lines, max_words = MODULE_MAX_LINES, MODULE_MAX_WORDS
        if module.name == "outside-repo.md":
            max_lines, max_words = CHECKLIST_MAX_LINES, CHECKLIST_MAX_WORDS
        lines = text.count("\n")
        if lines > max_lines:
            fail(f"{module.name} has {lines} lines, over {max_lines}")
        if words(text) > max_words:
            fail(f"{module.name} has {words(text)} words, over {max_words}")
        sections = re.split(r"\n(?=## )", text)
        for section in sections[1:]:
            heading = section.splitlines()[0]
            if CHECK_HEADING.match(heading) and words(section) > CHECK_MAX_WORDS:
                fail(f"{module.name}: '{heading}' has {words(section)} words, over {CHECK_MAX_WORDS}")
    ids = []
    for module, text in texts.items():
        if module.name != "sources.md":
            ids += CHECK_HEADING.findall(text)
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        fail(f"check IDs used twice: {', '.join(duplicates)}")
    return texts


def check_sources(cited):
    text = (REFS / "sources.md").read_text()
    records = {}
    for line in text.splitlines():
        if not line.startswith("| ") or line.startswith("| ID ") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            fail(f"sources.md row has {len(cells)} cells, not 7: {line[:60]}")
            continue
        source_id, provision, status, since, checked, how, url = cells
        if source_id in records:
            fail(f"sources.md has {source_id} twice")
        records[source_id] = cells
        if not provision or not since:
            fail(f"sources.md {source_id} has an empty field")
        if status not in STATUSES:
            fail(f"sources.md {source_id} has status '{status}'")
        if how not in HOW:
            fail(f"sources.md {source_id} has how '{how}'")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", checked):
            fail(f"sources.md {source_id} has checked date '{checked}'")
        if not url.startswith("https://"):
            fail(f"sources.md {source_id} has no https source")
    for source_id in sorted(cited - records.keys()):
        fail(f"(S: {source_id}) has no record in sources.md")
    for source_id in sorted(records.keys() - cited):
        fail(f"sources.md {source_id} is never cited")


def main():
    skill = check_skill()
    check_links(SKILL_DIR / "SKILL.md", skill)
    texts = check_modules()
    cited = set()
    for path, text in [(SKILL_DIR / "SKILL.md", skill), *texts.items()]:
        check_links(path, text)
        if path.name == "sources.md":
            continue
        for group in SOURCE_REF.findall(text):
            cited.update(group.split(", "))
    check_sources(cited)
    if failures:
        print(f"{len(failures)} failure(s):")
        for message in failures:
            print(f"  - {message}")
        sys.exit(1)
    print(f"OK: SKILL.md, {len(texts)} reference files, {len(cited)} cited sources")


if __name__ == "__main__":
    main()
