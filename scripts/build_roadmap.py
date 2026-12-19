"""Build the roadmap pages from the plan in roadmap/.

The plan of the course is kept as data, not as hand-written pages:

    roadmap/plan.toml         the stages, the evolution log and the texts of the overview
    roadmap/phases/*.toml     one file per phase, with a short entry for every iteration

(TOML is a simple text format for settings: `name = "value"` lines grouped under [headings].)

This script reads that data and writes the pages people read:

    ROADMAP.md                           the overview and one line for every iteration
    iterations/phase-NN-name/README.md   one page per phase, with every iteration in detail
    docs/coverage/*.md                   where each interview question from questions/ is covered

It also fills in a few marked blocks in pages that are otherwise written by hand: the size of
the plan in README.md, the list of phases in iterations/README.md, and the line of links
(previous, next, phase, roadmap) at the bottom of every iteration page.

Why do it this way? With hundreds of iterations, hand-written pages would soon disagree.
Here every fact is written once, and the script copies it to every page that needs it. The script
also checks the plan: for example, every question in the three question banks in questions/ must
be covered by at least one iteration.

Run:    uv run python scripts/build_roadmap.py
Check:  uv run python scripts/build_roadmap.py --check
        (writes nothing; exits with 1 if the plan has a problem or a page is out of date)

How the script works, from top to bottom:

    1. read_bank()        reads the three question banks
    2. read_plan()        reads the plan and gives every iteration its number
    3. link_questions()   connects questions to iterations and gives out the stars
    4. check_files()      compares the plan with the iteration pages that already exist
    5. render_...()       turn the data into the text of each page
    6. main()             runs the steps above and writes the pages
"""

import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

# The folder of the repo: this file is scripts/build_roadmap.py, so the repo is two levels up.
ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "roadmap"

# The three question banks. Short code -> (name, file in questions/).
# The plan refers to a question by its code and number, for example "DE 17".
BANKS = {
    "DE": ("Data engineering", "top500_de_engineer.md"),
    "AI": ("AI engineering", "top500_ai_engineer.md"),
    "ML": ("ML engineering", "top500_ml_engineer.md"),
}

# The six kinds of iteration, with the sentence that explains each one on the roadmap.
TYPES = {
    "Build": "Add one working piece to the product",
    "Lab": "Run an experiment: measure the options, compare them, write down the decision",
    "Foundations": "Build an idea from scratch, in a few lines of code, to see how it works inside",
    "Evolve": "Replace a part of the product with a better one, or undo an earlier choice",
    "Drill": "Solve an interview-style task against the clock",
    "Review": "Practise for the interview: a design exercise, a mock interview, a story",
}

# A track says which job a phase prepares you for. Phases of the ML track are optional.
TRACKS = {
    "DE": "Data engineering",
    "AI": "AI engineering",
    "DE+AI": "Both: skills that data engineers and AI engineers share",
    "ML": "Machine learning engineering (optional)",
}

# A star marks the iterations that prepare you for the questions asked most often.
# This is the share of iterations that get one: 0.30 means the best 30 percent.
STAR_SHARE = 0.30


# A dataclass is a short way to describe a record: a named group of values.
# The lines inside list the values and what kind each one is (str = text, int = whole number).


@dataclass
class Question:
    """One interview question from a bank."""

    bank: str
    num: int
    text: str
    percent: int  # chance, in percent, that the question comes up in one interview loop
    label: str  # the chance as the bank writes it: "55", "<5", or "6 (UAE/RU 15%)" with a note
    where: list = field(default_factory=list)  # iterations that cover it, in plan order


@dataclass
class Iteration:
    """One 30-minute step of the course, as the plan describes it."""

    id: str  # "000", "001", ... on the main path; "M01", "M02", ... for the optional ML part
    title: str
    slug: str  # the title in a form that is safe in file names: "tokens-and-generation"
    type: str  # one of TYPES
    do: str  # what you do in the iteration
    terms: str  # the new words it teaches
    ask: str  # one interview question you can answer afterwards
    bank: dict  # the bank questions it covers, for example {"DE": [1, 2], "AI": [430]}
    change: str  # what changes in the product (only for iterations that swap a part of it)
    phase: "Phase"
    score: float = 0.0  # expected number of interview questions this iteration prepares you for
    star: bool = False

    @property
    def file(self) -> str:
        """The name of the iteration's page. Every iteration is one Markdown file."""
        return f"{self.id}-{self.slug}.md"

    @property
    def path(self) -> Path:
        """Where the page is on disk."""
        return ROOT / "iterations" / self.phase.folder / self.file

    @property
    def built(self) -> bool:
        """True when the page has been written. Until then the iteration is only a plan."""
        return self.path.is_file()


@dataclass
class Phase:
    """A group of about ten iterations with one theme, for example "Streams I: Kafka"."""

    id: str  # "00" to "28" on the main path, "m1" to "m7" for the optional ML part
    slug: str
    title: str
    track: str  # one of TRACKS
    stage: int  # the number of the stage the phase belongs to
    story: str  # why the phase exists, in a few sentences
    outcome: str  # what works at the end of it
    needs: str  # which phases to do first, if that is not obvious
    iterations: list = field(default_factory=list)

    @property
    def folder(self) -> str:
        """The folder with the phase page and the iteration pages."""
        return f"phase-{self.id}-{self.slug}"

    @property
    def optional(self) -> bool:
        return self.track == "ML"

    @property
    def span(self) -> str:
        """The numbers of the first and the last iteration, for example "000–009"."""
        return f"{self.iterations[0].id}–{self.iterations[-1].id}"


def slugify(text: str) -> str:
    """Turn a title into a name for files and links: "Why GPUs?" becomes "why-gpus".

    Apostrophes are dropped ("shop's" becomes "shops"). Everything else that is not a letter
    or a digit becomes a hyphen.
    """
    text = text.lower().replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def anchor(heading: str) -> str:
    """The name GitHub gives a heading, so that a link can jump to it.

    GitHub's rule: lower case, remove everything except letters, digits, spaces and hyphens,
    then turn each space into a hyphen. "Phase 01: The shop's database" becomes
    "phase-01-the-shops-database", and a link to "#phase-01-the-shops-database" jumps there.
    """
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def cell(text: str) -> str:
    """Make text safe inside a Markdown table cell.

    A table row must be one line, and "|" separates the cells. So line breaks become spaces,
    and a "|" inside the text gets a backslash in front of it, which tells Markdown to print it.
    """
    return " ".join(text.split()).replace("|", "\\|")


# --------------------------------------------------------------------------- the question banks


def read_bank(code: str) -> dict:
    """Read one question bank into {number: Question}.

    The banks were written by hand in two layouts. The ML bank is a numbered list; the DE and AI
    banks are Markdown tables with seven columns. This function understands both, and skips every
    line that is not a question (headings, notes, the header row of a table).
    """
    path = ROOT / "questions" / BANKS[code][1]
    questions = {}
    for line in path.read_text().splitlines():
        if code == "ML":  # a numbered list: "24. LRU Cache (+TTL, +thread-safe) ~18%"
            # The pattern reads: a number, a dot, the question, then "~" and the chance in percent.
            found = re.match(r"^(\d+)\. (.+?) ~(\d+)%(.*)$", line)
            if found:
                num, text, percent, extra = found.groups()
                label = percent + (f" {extra.strip()}" if extra.strip() else "")
                questions[int(num)] = Question(code, int(num), text.strip(), int(percent), label)
            continue
        # A table row: "| 17 | question | ... |". Cut it into its cells.
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) != 7 or not re.fullmatch(r"\d+\*?", parts[0]):
            continue  # not a question row
        num = int(parts[0].rstrip("*"))
        label = parts[4] if code == "DE" else parts[5]  # the chance is in a different column
        percent = 3 if label.startswith("<") else int(label)  # "<5" means 1 to 4 percent
        questions[num] = Question(code, num, parts[1].rstrip("*").strip(), percent, label)
    return questions


def parse_bank_refs(spec: str, where: str, errors: list) -> dict:
    """Turn 'DE 1-3 30; AI 430' into {'DE': [1, 2, 3, 30], 'AI': [430]}.

    This is how an iteration in the plan says which bank questions it covers: banks are
    separated by ";", numbers by spaces, and "1-3" is short for "1 2 3". `where` is only used
    to say in which iteration a mistake is. Mistakes are added to the list `errors`.
    """
    refs = {}
    for part in filter(None, (p.strip() for p in spec.split(";"))):
        code, _, rest = part.partition(" ")
        if code not in BANKS:
            errors.append(f"{where}: unknown bank '{code}' in '{spec}'")
            continue
        nums = refs.setdefault(code, [])
        for token in rest.replace(",", " ").split():
            found = re.fullmatch(r"(\d+)(?:-(\d+))?", token)
            if not found:
                errors.append(f"{where}: cannot read '{token}' in '{spec}'")
                continue
            first, last = int(found[1]), int(found[2] or found[1])
            nums.extend(n for n in range(first, last + 1) if n not in nums)
    return refs


# --------------------------------------------------------------------------- the plan


def read_plan(errors: list) -> tuple:
    """Read roadmap/plan.toml and every phase file. Return (plan, list of phases).

    Iterations have no number in the plan. They are numbered here, in the order in which they
    appear, so nobody has to renumber anything by hand when the plan changes. Pages that are
    already written must keep their numbers: check_files() complains when they no longer fit.
    """
    plan = tomllib.loads((PLAN / "plan.toml").read_text())
    phases = []
    # Phase files in order: 00, 01, ... 28 first, then the optional ones m1 ... m7.
    files = sorted((PLAN / "phases").glob("*.toml"), key=lambda f: (f.name[0] == "m", f.name))
    counters = {False: 0, True: 0}  # the next number for core and for optional iterations
    for file in files:
        data = tomllib.loads(file.read_text())
        head = data["phase"]
        phase = Phase(
            id=head["id"],
            slug=head["slug"],
            title=head["title"],
            track=head["track"],
            stage=head["stage"],
            story=head["story"].strip(),
            outcome=head["outcome"].strip(),
            needs=head.get("needs", "").strip(),
        )
        if file.stem != f"{phase.id}-{phase.slug}":
            errors.append(f"{file.name}: the file name does not match id '{phase.id}-{phase.slug}'")
        if phase.track not in TRACKS:
            errors.append(f"{file.name}: unknown track '{phase.track}'")
        for item in data.get("iteration", []):
            number = counters[phase.optional]
            counters[phase.optional] += 1
            it_id = f"M{number + 1:02d}" if phase.optional else f"{number:03d}"
            where = f"{file.name} / {it_id} {item.get('title', '?')}"
            for key in ("title", "type", "do", "terms", "ask"):
                if not item.get(key, "").strip():
                    errors.append(f"{where}: '{key}' is missing")
            if item.get("type") not in TYPES:
                errors.append(f"{where}: unknown type '{item.get('type')}'")
            phase.iterations.append(
                Iteration(
                    id=it_id,
                    title=item.get("title", "?"),
                    slug=item.get("slug") or slugify(item.get("title", "")),
                    type=item.get("type", "?"),
                    do=item.get("do", "").strip(),
                    terms=item.get("terms", "").strip(),
                    ask=item.get("ask", "").strip(),
                    bank=parse_bank_refs(item.get("bank", ""), where, errors),
                    change=item.get("change", "").strip(),
                    phase=phase,
                )
            )
        if not phase.iterations:
            errors.append(f"{file.name}: the phase has no iterations")
        phases.append(phase)
    return plan, phases


def link_questions(phases: list, banks: dict, errors: list) -> None:
    """Attach iterations to the questions they cover, score the iterations, give out stars.

    The score of an iteration is the number of interview questions you can expect to meet from
    the ones it teaches. Example: it teaches three questions with a chance of 50%, 20% and 10%.
    In one interview loop you then expect 0.5 + 0.2 + 0.1 = 0.8 questions from this iteration.
    The iterations with the highest scores get a star.
    """
    iterations = [it for phase in phases for it in phase.iterations]
    # Step 1: write on every question which iterations cover it.
    for it in iterations:
        for code, nums in it.bank.items():
            for num in nums:
                if num not in banks[code]:
                    errors.append(f"{it.id} {it.title}: {code} {num} is not in the bank")
                else:
                    banks[code][num].where.append(it)
    # Step 2: every question must be covered, and its chance goes to the score of one iteration.
    for code, questions in banks.items():
        missing = [q.num for q in questions.values() if not q.where]
        if missing:
            errors.append(f"{code} bank: {len(missing)} questions are not covered: {missing}")
        for question in questions.values():
            if not question.where:
                continue
            first = question.where[0]  # the first iteration that covers a question gets the credit
            # The main path is scored with the DE and AI banks, the optional part with the ML bank.
            counts = (code == "ML") if first.phase.optional else (code != "ML")
            if counts:
                first.score += question.percent / 100
    # Step 3: the stars, separately for the main path and for the optional part.
    for optional in (False, True):
        group = sorted(
            (it for it in iterations if it.phase.optional == optional),
            key=lambda it: -it.score,
        )
        for it in group[: round(len(group) * STAR_SHARE)]:
            it.star = it.score > 0


def check_files(phases: list, errors: list) -> None:
    """Every iteration page on disk must be in the plan, under the same name.

    This catches a page that was left behind after its iteration was renamed or moved in the
    plan. A phase folder may hold only the phase page (README.md) and iteration pages.
    """
    planned = {f"{p.folder}/{it.file}" for p in phases for it in p.iterations}
    phase_folders = {p.folder for p in phases}
    for folder in sorted((ROOT / "iterations").glob("phase-*")):
        if folder.name not in phase_folders:
            errors.append(f"iterations/{folder.name}: this phase folder is not in the plan")
        for item in sorted(folder.iterdir()):
            name = f"{folder.name}/{item.name}"
            if item.is_dir():
                errors.append(f"iterations/{name}: an iteration is one file, not a folder")
            elif item.name != "README.md" and name not in planned:
                errors.append(f"iterations/{name}: not in the plan")


# --------------------------------------------------------------------------- the pages


def phase_heading(phase: Phase) -> str:
    """The heading of a phase, the same on every page: "Phase 01: The shop's database"."""
    return f"Phase {phase.id.upper()}: {phase.title}"


def iteration_heading(it: Iteration) -> str:
    """The heading of an iteration on its phase page: "030 · Top N per group ★"."""
    return f"{it.id} · {it.title}" + (" ★" if it.star else "")


def chance(question: Question) -> str:
    """The chance of a question as text: "55%", "<5%", or "6% (UAE/RU 15%)" if it has a note."""
    number, _, note = question.label.partition(" ")
    return f"{number}%" + (f" {note}" if note else "")


def hours(count: int) -> str:
    """How many hours `count` iterations of 30 minutes take: 3 gives "1.5", 4 gives "2"."""
    value = count / 2
    return f"{value:.0f}" if value == int(value) else f"{value:.1f}"


def bank_line(it: Iteration, banks: dict, base: str) -> str:
    """'DE 1 (55%), 2 (45%) · AI 430 (20%)' with a link to each bank's coverage page."""
    parts = []
    for code in BANKS:
        nums = it.bank.get(code)
        if nums:
            # Only the number of the chance is shown here, without the bank's note.
            items = ", ".join(f"{n} ({chance(banks[code][n]).split()[0]})" for n in nums)
            parts.append(f"[{code}]({base}docs/coverage/{code.lower()}.md) {items}")
    return " · ".join(parts)


def render_roadmap(plan: dict, phases: list, banks: dict) -> str:
    """The text of ROADMAP.md: the overview, the stages, the evolution log, every iteration.

    All render_... functions work the same way: they collect the lines of the page in the
    list `out` and join them at the end.
    """
    core = [p for p in phases if not p.optional]
    extra = [p for p in phases if p.optional]
    n_core = sum(len(p.iterations) for p in core)
    n_extra = sum(len(p.iterations) for p in extra)
    by_track = {t: sum(len(p.iterations) for p in phases if p.track == t) for t in TRACKS}
    by_type = {t: sum(it.type == t for p in phases for it in p.iterations) for t in TYPES}
    out = [
        "# Roadmap",
        "",
        "<!-- Generated by scripts/build_roadmap.py from roadmap/. Edit the files there. -->",
        "",
        plan["intro"].strip(),
        "",
        (
            f"**The size of the plan:** {n_core} iterations of 30 minutes on the main path "
            f"(about {hours(n_core)} hours), plus {n_extra} optional ones for machine learning "
            f"(about {hours(n_extra)} hours)."
        ),
        "",
        "## How to read this plan",
        "",
        plan["how_to_read"].strip(),
        "",
        "### Tracks",
        "",
        "| Track | What it is | Iterations |",
        "|---|---|---|",
    ]
    out += [f"| **{t}** | {TRACKS[t]} | {by_track[t]} |" for t in TRACKS]
    out += [
        "",
        "### Kinds of iteration",
        "",
        "| Type | What you do | Iterations |",
        "|---|---|---|",
    ]
    out += [f"| **{t}** | {TYPES[t]} | {by_type[t]} |" for t in TYPES]
    out += ["", "## Stages and phases", ""]
    for stage in plan["stage"]:
        mine = [p for p in phases if p.stage == stage["id"]]
        count = sum(len(p.iterations) for p in mine)
        out += [
            f"### Stage {stage['id']}: {stage['title']}",
            "",
            f"{stage['summary'].strip()} ({count} iterations, about {hours(count)} hours.)",
            "",
            "| Phase | Track | Iterations | What works at the end |",
            "|---|---|---|---|",
        ]
        for p in mine:
            out.append(
                f"| [{p.id.upper()} · {p.title}](#{anchor(phase_heading(p))}) | {p.track} "
                f"| {p.span} | {cell(p.outcome)} |"
            )
        out.append("")
    out += ["## How the product evolves", "", plan["evolution_intro"].strip(), ""]
    ids = {it.title: it.id for p in phases for it in p.iterations}
    out += ["| What changes | Track | The path | Why |", "|---|---|---|---|"]
    for chain in plan["chain"]:
        path = " → ".join(f"{what} ({ids[title]})" for what, title in chain["steps"])
        out.append(
            f"| **{chain['part']}** | {chain['track']} | {cell(path)} | {cell(chain['why'])} |"
        )
    out += ["", "## The interview question banks", "", plan["banks_intro"].strip(), ""]
    out += ["| Bank | Questions | Covered | Where |", "|---|---|---|---|"]
    for code, (name, _) in BANKS.items():
        total = len(banks[code])
        covered = sum(bool(q.where) for q in banks[code].values())
        out.append(
            f"| {name} ({code}) | {total} | {covered} | [docs/coverage/{code.lower()}.md]"
            f"(docs/coverage/{code.lower()}.md) |"
        )
    out += ["", "The summary by phase is in [docs/coverage/](docs/coverage/README.md).", ""]
    out += ["## Every iteration", ""]
    for p in phases:
        out += [
            f"### {phase_heading(p)}",
            "",
            (
                f"`{p.track}` · iterations {p.span} · about {hours(len(p.iterations))} hours · "
                f"[details](iterations/{p.folder}/README.md)"
            ),
            "",
            p.story,
            "",
        ]
        if p.needs:
            out += [f"**Do this phase after:** {p.needs}", ""]
        out += ["| # | Iteration | Type | What you do |", "|---|---|---|---|"]
        for it in p.iterations:
            star = " ★" if it.star else ""
            title = f"**{cell(it.title)}**"
            if it.built:  # the page exists, so the title becomes a link to it
                title = f"[{title}](iterations/{p.folder}/{it.file})"
            out.append(f"| {it.id} | {title}{star} | {it.type} | {cell(it.do)} |")
        out.append("")
    return "\n".join(out)


def render_phase(plan: dict, phase: Phase, phases: list, banks: dict) -> str:
    """The text of one phase page: iterations/phase-NN-name/README.md."""
    position = phases.index(phase)
    out = [
        f"# {phase_heading(phase)}",
        "",
        "<!-- Generated by scripts/build_roadmap.py from roadmap/phases/. Edit the file there. -->",
        "",
        f"`{phase.track}` · iterations {phase.span} · about {hours(len(phase.iterations))} hours"
        + (" · optional" if phase.optional else ""),
        "",
        phase.story,
        "",
        f"**What works at the end:** {phase.outcome}",
        "",
    ]
    if phase.needs:
        out += [f"**Do this phase after:** {phase.needs}", ""]
    out += [
        (
            "Each iteration takes 30 minutes. A ★ marks the iterations that cover the questions "
            "asked most often in interviews. *New words* are the terms the iteration teaches: you "
            "are not expected to know them yet. An iteration whose title is a link is ready to do; "
            "the others are planned."
        ),
        "",
        "## Iterations",
        "",
    ]
    for it in phase.iterations:
        heading = iteration_heading(it)
        if it.built:  # the page exists, so the title becomes a link to it
            heading = heading.replace(it.title, f"[{it.title}]({it.file})")
        out += [
            f"### {heading}",
            "",
            f"`{it.type}` · {it.do}",
            "",
        ]
        if it.change:
            out.append(f"- **What changes in the product:** {it.change}")
        out += [f"- **New words:** {it.terms}", f"- **Interview question:** {it.ask}"]
        refs = bank_line(it, banks, "../../")
        if refs:
            out.append(f"- **Question bank:** {refs}")
        out.append("")
    nav = []
    if position > 0:
        prev = phases[position - 1]
        nav.append(f"Previous: [{phase_heading(prev)}](../{prev.folder}/README.md)")
    if position + 1 < len(phases):
        nxt = phases[position + 1]
        nav.append(f"Next: [{phase_heading(nxt)}](../{nxt.folder}/README.md)")
    nav.append("[The whole roadmap](../../ROADMAP.md)")
    out += ["---", "", " · ".join(nav), ""]
    return "\n".join(out)


def page_of(it: Iteration) -> str:
    """The best place to open for an iteration, as a path from the top folder of the repo.

    If the iteration's page is written, that page. If not, its entry on the page of its phase.
    """
    folder = f"iterations/{it.phase.folder}"
    if it.built:
        return f"{folder}/{it.file}"
    return f"{folder}/README.md#{anchor(iteration_heading(it))}"


def render_coverage(code: str, banks: dict) -> str:
    """The text of docs/coverage/<bank>.md: every question and the iterations that cover it."""
    name, file = BANKS[code]
    questions = banks[code]
    out = [
        f"# Coverage: {name} question bank",
        "",
        "<!-- Generated by scripts/build_roadmap.py. Edit the plan in roadmap/, not this file. -->",
        "",
        (
            f"Every question from [questions/{file}](../../questions/{file}) and the iterations "
            "that prepare you for it. **Chance** is the bank's own estimate of how likely the "
            "question is to come up in one full interview loop. The first iteration in the list "
            "is where the question is taught; later ones come back to it. The questions are "
            "quoted exactly as the bank writes them, so some of them are not in English."
        ),
        "",
        "| # | Question | Chance | Iterations |",
        "|---|---|---|---|",
    ]
    for q in sorted(questions.values(), key=lambda q: q.num):
        where = ", ".join(f"[{it.id}](../../{page_of(it)})" for it in q.where)
        out.append(f"| {q.num} | {cell(q.text)} | {chance(q)} | {where or '**not covered**'} |")
    out.append("")
    return "\n".join(out)


def render_coverage_summary(plan: dict, phases: list, banks: dict) -> str:
    """The text of docs/coverage/README.md: how much of each bank every phase covers."""
    # For each bank: the number of its questions you can expect in one interview loop.
    totals = {code: sum(q.percent for q in qs.values()) / 100 for code, qs in banks.items()}
    out = [
        "# Question coverage",
        "",
        "<!-- Generated by scripts/build_roadmap.py. Edit the plan in roadmap/, not this file. -->",
        "",
        plan["coverage_intro"].strip(),
        "",
        "| Bank | Questions | Covered | Expected questions in one loop | Full list |",
        "|---|---|---|---|---|",
    ]
    for code, (name, _) in BANKS.items():
        covered = sum(bool(q.where) for q in banks[code].values())
        out.append(
            f"| {name} ({code}) | {len(banks[code])} | {covered} | {totals[code]:.0f} "
            f"| [{code.lower()}.md]({code.lower()}.md) |"
        )
    out += [
        "",
        "## Value by phase",
        "",
        (
            "*New questions* counts the questions a phase teaches for the first time. "
            "*Covered so far* is the share of each bank's total chance that you have covered "
            "once you finish the phase. It shows how much interview value each phase adds, and "
            "where you could stop."
        ),
        "",
        "| Phase | Track | Iterations | New questions DE / AI / ML | Covered so far DE / AI / ML |",
        "|---|---|---|---|---|",
    ]
    done = dict.fromkeys(BANKS, 0.0)  # the running total, bank by bank, as the phases go by
    for p in phases:
        new = dict.fromkeys(BANKS, 0)
        for code, questions in banks.items():
            for q in questions.values():
                if q.where and q.where[0].phase is p:
                    new[code] += 1
                    done[code] += q.percent / 100
        share = " / ".join(f"{100 * done[c] / totals[c]:.0f}%" for c in BANKS)
        out.append(
            f"| [{p.id.upper()} · {p.title}](../../iterations/{p.folder}/README.md) | {p.track} "
            f"| {len(p.iterations)} | {new['DE']} / {new['AI']} / {new['ML']} | {share} |"
        )
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------- blocks in hand-written pages


def fill_block(text: str, name: str, body: str, where: str, errors: list) -> str:
    """Replace one marked block in the text of a hand-written page, and return the new text.

    README.md is written by hand, but a few of its facts come from the plan, for example the
    number of iterations. Such a place is marked with two comment lines:

        <!-- plan:start (any note) -->
        ...this part is replaced...
        <!-- plan:end -->

    Everything between the two lines is replaced by `body`. The rest of the page is not
    touched. `name` is the word before ":start", and `where` names the page in error messages.
    """
    pattern = re.compile(rf"(<!-- {name}:start[^>]*-->\n).*?(<!-- {name}:end -->)", re.DOTALL)
    if not pattern.search(text):
        errors.append(
            f"{where}: the block '<!-- {name}:start --> ... <!-- {name}:end -->' is missing"
        )
        return text
    return pattern.sub(lambda found: found[1] + body.strip() + "\n" + found[2], text)


def render_status(phases: list) -> str:
    """One line for README.md: how much of the course is written so far."""
    everything = [it for p in phases for it in p.iterations]
    written = [it for it in everything if it.built]
    return (
        f"> **Status:** the plan is complete, and {len(written)} of its {len(everything)} "
        "iterations are written so far. See the [roadmap](ROADMAP.md) and the "
        "[progress table](iterations/README.md#progress)."
    )


def render_plan_summary(plan: dict, phases: list) -> str:
    """The size of the plan and a table of its stages, for README.md."""
    count = {t: sum(len(p.iterations) for p in phases if p.track == t) for t in TRACKS}
    core = count["DE"] + count["AI"] + count["DE+AI"]
    out = [
        (
            f"**{core} iterations** of 30 minutes on the main path (about {hours(core)} hours): "
            f"{count['DE']} for data engineering, {count['AI']} for AI engineering and "
            f"{count['DE+AI']} for skills that both jobs share. Another **{count['ML']} optional** "
            f"iterations (about {hours(count['ML'])} hours) are for machine learning engineering."
        ),
        "",
        "| Stage | What it adds | Phases | Iterations |",
        "|---|---|---|---|",
    ]
    for stage in plan["stage"]:
        mine = [p for p in phases if p.stage == stage["id"]]
        span = (
            f"{mine[0].id.upper()}–{mine[-1].id.upper()}" if len(mine) > 1 else mine[0].id.upper()
        )
        out.append(
            f"| **{stage['id']} · {stage['title']}** | {cell(stage['short'])} | {span} "
            f"| {sum(len(p.iterations) for p in mine)} |"
        )
    return "\n".join(out)


def render_nav(it: Iteration, everything: list) -> str:
    """The line of links at the bottom of an iteration page: previous, next, phase, roadmap.

    `everything` is the list of all iterations in the order of the course. A neighbour whose
    page is written becomes a link. One that is only planned is named without a link.
    """

    def name(other: Iteration) -> str:
        if not other.built:
            return f"*{other.title}* (planned)"
        # Both pages are in iterations/phase-.../, so the way from one to the other is
        # "the file" inside the same phase, and "../other phase/the file" otherwise.
        folder = "" if other.phase is it.phase else f"../{other.phase.folder}/"
        return f"[{other.id} · {other.title}]({folder}{other.file})"

    position = everything.index(it)
    parts = []
    if position > 0:
        parts.append(f"**Previous:** {name(everything[position - 1])}")
    if position + 1 < len(everything):
        parts.append(f"**Next:** {name(everything[position + 1])}")
    parts.append(f"[{phase_heading(it.phase)}](README.md)")
    parts.append("[Roadmap](../../ROADMAP.md)")
    return " · ".join(parts)


def render_phase_list(plan: dict, phases: list) -> str:
    """The table of all phases, for iterations/README.md."""
    stages = {stage["id"]: stage["title"] for stage in plan["stage"]}
    out = ["| Stage | Phase | Track | Iterations | Written |", "|---|---|---|---|---|"]
    for p in phases:
        written = sum(it.built for it in p.iterations)
        out.append(
            f"| {p.stage} · {stages[p.stage]} | [{p.id.upper()} · {p.title}]({p.folder}/README.md) "
            f"| {p.track} | {p.span} | {written} of {len(p.iterations)} |"
        )
    return "\n".join(out)


# --------------------------------------------------------------------------- main


def show_problems(errors: list) -> int:
    """Print the list of problems. Return 1, the number a program gives back when it failed."""
    print(f"\n{len(errors)} problems:")
    for error in errors:
        print("  - " + error)
    return 1


def main() -> int:
    """Read everything, check it, and write the pages. Return 0 if all is well, 1 if not."""
    check_only = "--check" in sys.argv
    errors = []  # every check adds its problems here; they are all shown together at the end
    banks = {code: read_bank(code) for code in BANKS}
    plan, phases = read_plan(errors)
    link_questions(phases, banks, errors)
    check_files(phases, errors)
    # Titles must be unique, because the plan and the pages refer to an iteration by its title.
    titles = [it.title for p in phases for it in p.iterations]
    for title in sorted({t for t in titles if titles.count(t) > 1}):
        errors.append(f"two iterations share the title '{title}'")
    for chain in plan["chain"]:
        for _, title in chain["steps"]:
            if title not in titles:
                errors.append(f"evolution log '{chain['part']}': no iteration called '{title}'")

    by_track = {t: sum(len(p.iterations) for p in phases if p.track == t) for t in TRACKS}
    print("Iterations by track: " + ", ".join(f"{t} {n}" for t, n in by_track.items()))
    for code in BANKS:
        covered = sum(bool(q.where) for q in banks[code].values())
        print(f"{code} bank: {covered} of {len(banks[code])} questions covered")
    if errors:
        return show_problems(errors)

    # Build the text of every page in memory first: {where the page goes: its text}.
    pages = {ROOT / "ROADMAP.md": render_roadmap(plan, phases, banks)}
    for phase in phases:
        page = ROOT / "iterations" / phase.folder / "README.md"
        pages[page] = render_phase(plan, phase, phases, banks)
    for code in BANKS:
        pages[ROOT / "docs" / "coverage" / f"{code.lower()}.md"] = render_coverage(code, banks)
    pages[ROOT / "docs" / "coverage" / "README.md"] = render_coverage_summary(plan, phases, banks)
    # Two pages are written by hand. Only their marked blocks are filled in.
    readme = ROOT / "README.md"
    text = fill_block(readme.read_text(), "status", render_status(phases), "README.md", errors)
    text = fill_block(text, "plan", render_plan_summary(plan, phases), "README.md", errors)
    pages[readme] = text
    index = ROOT / "iterations" / "README.md"
    pages[index] = fill_block(
        index.read_text(), "phases", render_phase_list(plan, phases), "iterations/README.md", errors
    )
    # Every iteration page that is written gets its line of links at the bottom.
    everything = [it for p in phases for it in p.iterations]
    for it in everything:
        if it.built:
            where = str(it.path.relative_to(ROOT))
            pages[it.path] = fill_block(
                it.path.read_text(), "nav", render_nav(it, everything), where, errors
            )
    if errors:
        return show_problems(errors)

    # Compare with what is on disk. A page is "out of date" when its text would change.
    pages = {path: text.rstrip("\n") + "\n" for path, text in pages.items()}
    stale = [p for p, text in pages.items() if not p.exists() or p.read_text() != text]
    if check_only:
        for path in stale:
            print(f"  - {path.relative_to(ROOT)} is out of date")
        if stale:
            print(
                f"\n{len(stale)} pages are out of date. Run: uv run python scripts/build_roadmap.py"
            )
            return 1
        print("The plan is consistent and every page is up to date.")
        return 0
    # Write only the pages whose text changed, so that git shows only real changes.
    for path in stale:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(pages[path])
    print(f"Wrote {len(stale)} of {len(pages)} pages.")
    return 0


# Run main() when this file is started as a program, but not when another file imports it.
if __name__ == "__main__":
    sys.exit(main())
