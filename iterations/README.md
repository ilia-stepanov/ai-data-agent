# Iterations

The project grows in **30-minute iterations**, grouped into folders by phase. The [roadmap](../ROADMAP.md) describes all 112 of them.

All key terms from every iteration are collected in the [glossary](../docs/glossary.md), for interview revision.

## How an iteration works

| Minutes | Step | File |
|---|---|---|
| 0–5 | **Quiz before.** Answer from what you already know. Write your answers down, then check them. | `quiz-before.md` |
| 5–10 | **Theory.** Read the concepts and key terms, focusing on the questions you got wrong. | `theory.md` |
| 10–20 | **Work.** Follow the steps, run the code, read it line by line. | `README.md` |
| 20–25 | **Quiz after.** About what you just did and saw. | `quiz-after.md` |
| 25–30 | **Interview practice.** Answer two questions out loud, then compare with the model answers. | `interview-questions.md` |

Every quiz has 10 questions with answers A to D. All answers, with explanations, are in one section at the end of each quiz. The theory contains what you need to answer both quizzes.

**Everything is written in plain English, for someone with no background.** Every term is explained the first time it appears in each file, with an example. If something is still unclear, that is a bug in the material: fix it. The full writing rules are in [CLAUDE.md](../CLAUDE.md).

## The four kinds of iteration

| Type | What you do in the work step |
|---|---|
| **Build** | Add one working piece to the product |
| **Lab** | Run an experiment, compare the options, and record a decision in [docs/decisions/](../docs/decisions/) |
| **Foundations** | Build a concept from scratch to understand it. The code lives in `labs/`, not in the product |
| **Review** | Do a system-design exercise or a mock interview. Both quizzes are cumulative |

## Progress

Add a row when you finish an iteration. The gap between the two scores is what you learned.

| # | Iteration | Type | Before | After | Date |
|---|---|---|---|---|---|
| 000 | [Setup and first LLM call](phase-0-llm-inference/000-setup-and-first-llm-call/) | Build | /10 | /10 | |
| 001 | [Tokens and generation](phase-0-llm-inference/001-tokens-and-generation/) | Lab | /10 | /10 | |

## Phases

| Phase | Folder | Iterations |
|---|---|---|
| 0 | [phase-0-llm-inference](phase-0-llm-inference/) | 000–010 |
| 1 | phase-1-llm-apps | 011–019 |
| 2 | phase-2-data-platform | 020–035 |
| 3 | phase-3-text-to-sql | 036–045 |
| 4 | phase-4-retrieval | 046–058 |
| 5 | phase-5-agent-engineering | 059–072 |
| 6 | phase-6-streaming | 073–081 |
| 7 | phase-7-production | 082–093 |
| 8 | phase-8-fine-tuning | 094–103 |
| 9 | phase-9-flywheel-and-capstone | 104–111 |
