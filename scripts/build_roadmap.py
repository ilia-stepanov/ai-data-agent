"""Build the roadmap pages from the plan in roadmap/.

The plan is data: roadmap/plan.toml (stages and the evolution log) and one file per phase in
roadmap/phases/. This script turns that data into the pages people read:

    ROADMAP.md                           the overview and a one-line description of every iteration
    iterations/phase-NN-name/README.md   one page per phase, with every iteration in detail
    docs/coverage/*.md                   where each interview question from questions/ is covered

It also checks the plan: every interview question must be covered by at least one iteration.

Run:    uv run python scripts/build_roadmap.py
Check:  uv run python scripts/build_roadmap.py --check   (writes nothing, exits with 1 on problems)
"""

import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "roadmap"

# Bank code -> (name, file in questions/)
BANKS = {
    "DE": ("Data engineering", "top500_de_engineer.md"),
    "AI": ("AI engineering", "top500_ai_engineer.md"),
    "ML": ("ML engineering", "top500_ml_engineer.md"),
}

TYPES = {
    "Build": "Add one working piece to the product",
    "Lab": "Run an experiment: measure the options, compare them, write down the decision",
    "Foundations": "Build an idea from scratch, in a few lines of code, to see how it works inside",
    "Evolve": "Replace a part of the product with a better one, or undo an earlier choice",
    "Drill": "Solve an interview-style task against the clock",
    "Review": "Practise for the interview: a design exercise, a mock interview, a story",
}

TRACKS = {
    "DE": "Data engineering",
    "AI": "AI engineering",
    "DE+AI": "Both: skills that data engineers and AI engineers share",
    "ML": "Machine learning engineering (optional)",
}

STAR_SHARE = 0.30  # the share of iterations that get a star


@dataclass
class Question:
    bank: str
    num: int
    text: str
    percent: int  # chance, in percent, that the question comes up in one interview loop
    label: str  # the chance as the bank writes it, for example "55" or "<5"
    where: list = field(default_factory=list)  # iterations that cover it, in plan order


@dataclass
class Iteration:
    id: str
    title: str
    slug: str
    type: str
    do: str
    terms: str
    ask: str
    bank: dict
    change: str
    phase: "Phase"
    score: float = 0.0  # expected number of interview questions this iteration prepares you for
    star: bool = False

    @property
    def folder(self) -> str:
        return f"{self.id}-{self.slug}"

    @property
    def built(self) -> bool:
        return (ROOT / "iterations" / self.phase.folder / self.folder).is_dir()


@dataclass
class Phase:
    id: str
    slug: str
    title: str
    track: str
    stage: int
    story: str
    outcome: str
    needs: str
    iterations: list = field(default_factory=list)

    @property
    def folder(self) -> str:
        return f"phase-{self.id}-{self.slug}"

    @property
    def optional(self) -> bool:
        return self.track == "ML"

    @property
    def span(self) -> str:
        return f"{self.iterations[0].id}–{self.iterations[-1].id}"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def cell(text: str) -> str:
    """Make text safe inside a Markdown table cell."""
    return " ".join(text.split()).replace("|", "\\|")


# --------------------------------------------------------------------------- the question banks


def read_bank(code: str) -> dict:
    """Read one question bank into {number: Question}."""
    path = ROOT / "questions" / BANKS[code][1]
    questions = {}
    for line in path.read_text().splitlines():
        if code == "ML":  # a numbered list: "24. LRU Cache (+TTL, +thread-safe) ~18%"
            found = re.match(r"^(\d+)\. (.+?) ~(\d+)%(.*)$", line)
            if found:
                num, text, percent, extra = found.groups()
                label = percent + (f" {extra.strip()}" if extra.strip() else "")
                questions[int(num)] = Question(code, int(num), text.strip(), int(percent), label)
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) != 7 or not re.fullmatch(r"\d+\*?", parts[0]):
            continue  # not a question row
        num = int(parts[0].rstrip("*"))
        label = parts[4] if code == "DE" else parts[5]
        percent = 3 if label.startswith("<") else int(label)  # "<5" means 1 to 4 percent
        questions[num] = Question(code, num, parts[1].rstrip("*").strip(), percent, label)
    return questions


def parse_bank_refs(spec: str, where: str, errors: list) -> dict:
    """Turn 'DE 1-3 30; AI 430' into {'DE': [1, 2, 3, 30], 'AI': [430]}."""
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
    plan = tomllib.loads((PLAN / "plan.toml").read_text())
    phases = []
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
    """Attach iterations to the questions they cover, score the iterations, give out stars."""
    iterations = [it for phase in phases for it in phase.iterations]
    for it in iterations:
        for code, nums in it.bank.items():
            for num in nums:
                if num not in banks[code]:
                    errors.append(f"{it.id} {it.title}: {code} {num} is not in the bank")
                else:
                    banks[code][num].where.append(it)
    for code, questions in banks.items():
        missing = [q.num for q in questions.values() if not q.where]
        if missing:
            errors.append(f"{code} bank: {len(missing)} questions are not covered: {missing}")
        for question in questions.values():
            if not question.where:
                continue
            first = question.where[0]  # the first iteration that covers a question gets the credit
            counts = (code == "ML") if first.phase.optional else (code != "ML")
            if counts:
                first.score += question.percent / 100
    for optional in (False, True):
        group = sorted(
            (it for it in iterations if it.phase.optional == optional),
            key=lambda it: -it.score,
        )
        for it in group[: round(len(group) * STAR_SHARE)]:
            it.star = it.score > 0


def check_folders(phases: list, errors: list) -> None:
    """Every iteration folder on disk must be in the plan, under the same name."""
    planned = {f"{p.folder}/{it.folder}" for p in phases for it in p.iterations}
    phase_folders = {p.folder for p in phases}
    for folder in sorted((ROOT / "iterations").glob("phase-*")):
        if folder.name not in phase_folders:
            errors.append(f"iterations/{folder.name}: this phase folder is not in the plan")
        for sub in sorted(p for p in folder.iterdir() if p.is_dir()):
            if f"{folder.name}/{sub.name}" not in planned:
                errors.append(f"iterations/{folder.name}/{sub.name}: not in the plan")


# --------------------------------------------------------------------------- the pages


def hours(count: int) -> str:
    value = count / 2
    return f"{value:.0f}" if value == int(value) else f"{value:.1f}"


def bank_line(it: Iteration, banks: dict, base: str) -> str:
    """'DE 1 (55%), 2 (45%) · AI 430 (20%)' with a link to each bank's coverage page."""
    parts = []
    for code in BANKS:
        nums = it.bank.get(code)
        if nums:
            items = ", ".join(f"{n} ({banks[code][n].label.split()[0]}%)" for n in nums)
            parts.append(f"[{code}]({base}docs/coverage/{code.lower()}.md) {items}")
    return " · ".join(parts)


def render_roadmap(plan: dict, phases: list, banks: dict) -> str:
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
        f"**The size of the plan:** {n_core} iterations of 30 minutes on the main path "
        f"(about {hours(n_core)} hours), plus {n_extra} optional ones for machine learning "
        f"(about {hours(n_extra)} hours).",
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
                f"| [{p.id.upper()} · {p.title}](#phase-{p.id}-{slugify(p.title)}) | {p.track} "
                f"| {p.span} | {cell(p.outcome)} |"
            )
        out.append("")
    out += ["## How the product evolves", "", plan["evolution_intro"].strip(), ""]
    ids = {it.title: it.id for p in phases for it in p.iterations}
    out += ["| What changes | Track | The path | Why |", "|---|---|---|---|"]
    for chain in plan["chain"]:
        path = " → ".join(f"{what} ({ids[title]})" for what, title in chain["steps"])
        out.append(f"| **{chain['part']}** | {chain['track']} | {cell(path)} | {cell(chain['why'])} |")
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
            f"### Phase {p.id.upper()}: {p.title}",
            "",
            f"`{p.track}` · iterations {p.span} · about {hours(len(p.iterations))} hours · "
            f"[details](iterations/{p.folder}/README.md)",
            "",
            p.story,
            "",
        ]
        if p.needs:
            out += [f"**Do this phase after:** {p.needs}", ""]
        out += ["| # | Iteration | Type | What you do |", "|---|---|---|---|"]
        for it in p.iterations:
            star = " ★" if it.star else ""
            out.append(f"| {it.id} | **{cell(it.title)}**{star} | {it.type} | {cell(it.do)} |")
        out.append("")
    return "\n".join(out)


def render_phase(plan: dict, phase: Phase, phases: list, banks: dict) -> str:
    position = phases.index(phase)
    out = [
        f"# Phase {phase.id.upper()}: {phase.title}",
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
        "Each iteration takes 30 minutes. A ★ marks the iterations that cover the questions "
        "asked most often in interviews. *New words* are the terms the iteration teaches: you "
        "are not expected to know them yet.",
        "",
        "## Iterations",
        "",
    ]
    for it in phase.iterations:
        title = f"[{it.title}]({it.folder}/)" if it.built else it.title
        out += [
            f"### {it.id} · {title}" + (" ★" if it.star else ""),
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
        nav.append(f"Previous: [Phase {prev.id.upper()}: {prev.title}](../{prev.folder}/README.md)")
    if position + 1 < len(phases):
        nxt = phases[position + 1]
        nav.append(f"Next: [Phase {nxt.id.upper()}: {nxt.title}](../{nxt.folder}/README.md)")
    nav.append("[The whole roadmap](../../ROADMAP.md)")
    out += ["---", "", " · ".join(nav), ""]
    return "\n".join(out)


def render_coverage(code: str, banks: dict) -> str:
    name, file = BANKS[code]
    questions = banks[code]
    out = [
        f"# Coverage: the {name.lower()} question bank",
        "",
        "<!-- Generated by scripts/build_roadmap.py. Edit the plan in roadmap/, not this file. -->",
        "",
        f"Every question from [questions/{file}](../../questions/{file}) and the iterations that "
        "prepare you for it. **Chance** is the bank's own estimate of how likely the question is "
        "to come up in one full interview loop. The first iteration in the list is where the "
        "question is taught; later ones come back to it.",
        "",
        "| # | Question | Chance | Iterations |",
        "|---|---|---|---|",
    ]
    for q in sorted(questions.values(), key=lambda q: q.num):
        where = ", ".join(f"[{it.id}](../../iterations/{it.phase.folder}/README.md)" for it in q.where)
        out.append(f"| {q.num} | {cell(q.text)} | {cell(q.label)}% | {where or '**not covered**'} |")
    out.append("")
    return "\n".join(out)


def render_coverage_summary(plan: dict, phases: list, banks: dict) -> str:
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
        "*New questions* counts the questions a phase teaches for the first time. *Covered so far* "
        "is the share of each bank's total chance that you have covered once you finish the phase. "
        "It shows how much interview value each phase adds, and where you could stop.",
        "",
        "| Phase | Track | Iterations | New questions DE / AI / ML | Covered so far DE / AI / ML |",
        "|---|---|---|---|---|",
    ]
    done = dict.fromkeys(BANKS, 0.0)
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


# --------------------------------------------------------------------------- main


def main() -> int:
    check_only = "--check" in sys.argv
    errors = []
    banks = {code: read_bank(code) for code in BANKS}
    plan, phases = read_plan(errors)
    link_questions(phases, banks, errors)
    check_folders(phases, errors)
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
        print(f"\n{len(errors)} problems:")
        for error in errors:
            print("  - " + error)
        return 1
    if check_only:
        print("The plan is consistent.")
        return 0

    pages = {ROOT / "ROADMAP.md": render_roadmap(plan, phases, banks)}
    for phase in phases:
        page = ROOT / "iterations" / phase.folder / "README.md"
        pages[page] = render_phase(plan, phase, phases, banks)
    for code in BANKS:
        pages[ROOT / "docs" / "coverage" / f"{code.lower()}.md"] = render_coverage(code, banks)
    pages[ROOT / "docs" / "coverage" / "README.md"] = render_coverage_summary(plan, phases, banks)
    changed = 0
    for path, text in pages.items():
        text = text.rstrip("\n") + "\n"
        if not path.exists() or path.read_text() != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            changed += 1
    print(f"Wrote {changed} of {len(pages)} pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
