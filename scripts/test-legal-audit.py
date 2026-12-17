#!/usr/bin/env python3
"""Check the structure of ai-compliance's /compliance-legal-audit skill.

Run from the repository root:

    python3 scripts/test-legal-audit.py

The skill is plugins/ai-compliance/skills/compliance-legal-audit: SKILL.md plus topic
modules in references/. The agent loads only the modules a repo triggers, so the files
must stay short, every module must be reachable from SKILL.md, and every law fact must
point to a dated record in references/sources.md.

The cases cover size budgets (lines and words for SKILL.md, each module, each check
section and the frontmatter description), a frontmatter description that YAML can parse,
links (every file in references/ is linked from SKILL.md, and every relative link
resolves), check IDs (unique, and every ID the text names exists), source citations
(well formed, every `(S: id)` has a record, every record is used, and a line that cites
an `upcoming` record states its start date), and the record fields (status, how it was
checked, a real ISO date and an https URL). It warns, without failing, when an `upcoming`
record's start date has passed, so the record gets updated.

Exits 1 and lists every failure. Standard library only.
"""

import re
import sys
from datetime import date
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
OPENER = "(S:"
ID_LETTERS = "CELPKUAM"  # the letters check IDs use; add one here when a new check family starts
ID_MENTION = re.compile(rf"\b([{ID_LETTERS}]\d{{1,2}})\b")
INCLUDED_IDS = re.compile(r"\(includes ([A-Z]\d+(?: and [A-Z]\d+)*)\)")
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
CHECK_HEADING = re.compile(r"^## ([A-Z]\d+)\. ", re.M)

failures = []
warnings = []


def valid_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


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
    else:
        value = description.group(1)
        quoted = len(value) > 1 and value[0] == value[-1] and value[0] in "\"'"
        inner = value[1:-1] if quoted else value
        if len(inner) > DESCRIPTION_MAX_CHARS:
            fail(f"description has {len(inner)} characters, over {DESCRIPTION_MAX_CHARS}")
        if not quoted and (": " in value or " #" in value or value[0] in "&*!|>%@`[{\"'"):
            fail("description is an unquoted YAML scalar that YAML can't parse; quote it")
        if quoted and value[0] == '"' and ('"' in inner or "\\" in inner):
            fail("description has a double quote or a backslash inside double quotes")
        if quoted and value[0] == "'" and "'" in inner.replace("''", ""):
            fail("description has an unescaped single quote inside single quotes")
    if (SKILL_DIR / "checks.md").exists():
        fail("checks.md is back; the checks live in references/")
    linked = {Path(m).name for m in LINK.findall(text) if m.startswith("references/")}
    for module in sorted(REFS.glob("*.md")):
        if module.name not in linked:
            fail(f"SKILL.md doesn't link references/{module.name}")
    return text


def check_links(path, text):
    text = re.sub(r"`[^`\n]*`", "", text)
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
            for included in INCLUDED_IDS.findall(text):
                ids += included.split(" and ")
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        fail(f"check IDs used twice: {', '.join(duplicates)}")
    for check_id in sorted(set(ids)):
        if check_id[0] not in ID_LETTERS:
            fail(f"check {check_id} uses a letter that isn't in ID_LETTERS")
    known = set(ids)
    for module, text in texts.items():
        for included in INCLUDED_IDS.findall(text):
            known.update(included.split(" and "))
    for path, text in [(SKILL_DIR / "SKILL.md", (SKILL_DIR / "SKILL.md").read_text()), *texts.items()]:
        if path.name == "sources.md":
            continue
        for mention in sorted(set(ID_MENTION.findall(text)) - known):
            fail(f"{path.name} names check {mention}, which no module defines")
    return texts


def check_sources(cited):
    text = (REFS / "sources.md").read_text()
    records = {}
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith(("| ", "|---")):
            fail(f"sources.md row isn't a table row: {line[:60]}")
            continue
        if not line.startswith("| ") or line.startswith("| ID "):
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
        if status in ("in force", "upcoming", "stayed") and not re.search(r"\d{4}", since):
            fail(f"sources.md {source_id} is {status} but its in-force column has no date")
        if status == "upcoming":
            start = re.search(r"\d{4}-\d{2}-\d{2}", since)
            if not start or not valid_date(start.group(0)):
                fail(f"sources.md {source_id} is upcoming but has no valid start date")
            elif date.fromisoformat(start.group(0)) <= date.today():
                warnings.append(f"sources.md {source_id} is still upcoming, but its start date {start.group(0)} has passed; update its status")
        if status not in STATUSES:
            fail(f"sources.md {source_id} has status '{status}'")
        if how not in HOW:
            fail(f"sources.md {source_id} has how '{how}'")
        if not valid_date(checked):
            fail(f"sources.md {source_id} has checked date '{checked}'")
        if not url.startswith("https://"):
            fail(f"sources.md {source_id} has no https source")
    for source_id in sorted(cited - records.keys()):
        fail(f"(S: {source_id}) has no record in sources.md")
    for source_id in sorted(records.keys() - cited):
        fail(f"sources.md {source_id} is never cited")
    return records


def check_upcoming(texts, records):
    for path, text in texts:
        for line in text.splitlines():
            for group in SOURCE_REF.findall(line):
                for source_id in group.split(", "):
                    record = records.get(source_id)
                    if not record:
                        continue
                    status = record[2]
                    if status == "upcoming":
                        start = re.search(r"\d{4}-\d{2}-\d{2}", record[3])
                        if start and start.group(0) not in line:
                            fail(f"{path.name} cites upcoming {source_id} without its start date {start.group(0)}")
                    if status == "pending" and "pending" not in line:
                        fail(f"{path.name} cites pending {source_id} without saying it is pending")
                    if status == "stayed" and not re.search(r"stay|holds back|restrain", line):
                        fail(f"{path.name} cites stayed {source_id} without saying enforcement is stayed")


def main():
    skill = check_skill()
    texts = check_modules()
    cited = set()
    citing = []
    for path, text in [(SKILL_DIR / "SKILL.md", skill), *texts.items()]:
        check_links(path, text)
        if path.name == "sources.md":
            continue
        citing.append((path, text))
        start = text.find(OPENER)
        while start != -1:
            if not SOURCE_REF.match(text, start):
                fail(f"{path.name} has a malformed citation at {text[start:start + 30]!r}")
            start = text.find(OPENER, start + 1)
        for group in SOURCE_REF.findall(text):
            cited.update(group.split(", "))
    records = check_sources(cited)
    check_upcoming(citing, records)
    for message in warnings:
        print(f"WARN: {message}")
    if failures:
        print(f"{len(failures)} failure(s):")
        for message in failures:
            print(f"  - {message}")
        sys.exit(1)
    print(f"OK: SKILL.md, {len(texts)} reference files, {len(cited)} cited sources")


if __name__ == "__main__":
    main()
