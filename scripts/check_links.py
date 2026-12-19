"""Check the links between the pages of this repo.

Markdown pages link to each other like this:

    [the roadmap](../ROADMAP.md)                  a link to a file
    [key terms](000-setup.md#key-terms)           a link to a heading inside a file
    [the answers](#answers)                       a link to a heading on the same page

A link breaks when a file is renamed or a heading is reworded, and nobody notices until a
reader clicks on it. This script finds every link that points to a file or to a heading inside
this repo, and checks that the target is there. Links to web sites (https://...) are not
checked.

Run:  uv run python scripts/check_links.py
"""

import re
import sys
from pathlib import Path
from urllib.parse import unquote

# build_roadmap.py is the script next to this one. We borrow its anchor() function, which
# knows how GitHub turns a heading into the name that a link can jump to.
from build_roadmap import anchor

# The folder of the repo: this file is scripts/check_links.py, so the repo is two levels up.
ROOT = Path(__file__).resolve().parent.parent

# Folders that are not checked. The question banks in questions/ are kept exactly as they
# were written, so they are left alone.
SKIP = {"questions", "node_modules"}

# A regular expression is a pattern that describes what a piece of text looks like.
# This one describes a Markdown link: "[some text](target)". The part in round brackets
# that it catches is the target.
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def markdown_files() -> list:
    """Return every Markdown file of the repo, except hidden folders and the ones in SKIP.

    A hidden folder is one whose name starts with a dot, such as .git or .venv.
    """
    files = []
    for path in sorted(ROOT.rglob("*.md")):
        parts = path.relative_to(ROOT).parts
        if parts[0] in SKIP or any(part.startswith(".") for part in parts):
            continue
        files.append(path)
    return files


def without_code(text: str) -> str:
    """Remove code from a page: a link inside code is an example, not a real link.

    Two kinds of code are removed: code blocks (the lines between two lines that start with
    ```) and inline code (text between two backticks on one line).
    """
    lines = []
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            lines.append(re.sub(r"`[^`]*`", "", line))
    return "\n".join(lines)


def headings(path: Path) -> set:
    """Return the names of all headings of a page, the way a link has to spell them.

    "## Key terms" gets the name "key-terms". If two headings of a page have the same name,
    GitHub adds "-1" to the second one, "-2" to the third, and so on.
    """
    names = set()
    in_code = False
    for line in path.read_text().splitlines():
        if line.startswith("```"):
            in_code = not in_code
        found = re.match(r"#{1,6} (.+)$", line)
        if in_code or not found:
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", found[1])  # "[text](link)" -> "text"
        text = re.sub(r"[*`]", "", text).strip()  # drop the marks for bold, italics and code
        name = anchor(text)
        if name in names:  # a repeated heading: find the first free number
            number = 1
            while f"{name}-{number}" in names:
                number += 1
            name = f"{name}-{number}"
        names.add(name)
    return names


def check_file(path: Path, known: dict) -> list:
    """Check every link of one page. Return a list of problems, one sentence each.

    `known` remembers the headings of pages that were already read, so that no page is read
    twice: {page: set of heading names}.
    """
    problems = []
    for target in LINK.findall(without_code(path.read_text())):
        if re.match(r"[a-z]+:", target):  # https:, http:, mailto: lead out of the repo
            continue
        # A target is "file", "file#heading" or "#heading". Cut it into the two parts.
        file_part, _, heading = unquote(target).partition("#")
        page = (path.parent / file_part).resolve() if file_part else path
        if not page.exists():
            problems.append(f"'{target}' leads to a file that does not exist")
        elif heading and page.suffix == ".md":
            if page not in known:
                known[page] = headings(page)
            if heading not in known[page]:
                problems.append(f"'{target}' leads to a heading that does not exist")
    return problems


def main() -> int:
    """Check all pages. Return 0 if every link is fine, 1 if not."""
    files = markdown_files()
    known = {}
    total = 0
    for path in files:
        for problem in check_file(path, known):
            print(f"{path.relative_to(ROOT)}: {problem}")
            total += 1
    print(f"{len(files)} pages checked, {total} broken links.")
    return 1 if total else 0


# Run main() when this file is started as a program, but not when another file imports it.
if __name__ == "__main__":
    sys.exit(main())
