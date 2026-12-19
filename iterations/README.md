# Iterations

The course grows in **iterations of 30 minutes**. Each iteration is **one page**, and the pages are grouped into folders by phase (a phase is a group of about ten iterations on one topic). The [roadmap](../ROADMAP.md) describes all of them.

All key terms from every iteration are collected in the [glossary](../docs/glossary.md), for revision before an interview.

## How to work through an iteration

Open the page and go from top to bottom. Do not scroll to the end early: that is where the answers are.

| Minutes | Part of the page | What you do |
|---|---|---|
| 0–5 | **Quiz before** | Answer 10 questions from what you already know. Type your answer on the **Your answer** line under each question. Guessing is fine. Then check yourself in the answers at the end of the page. |
| 5–10 | **Theory** | Read the ideas and the key terms. Look hardest at what you got wrong in the quiz. |
| 10–20 | **Practice** | Follow the steps: run the code, read it line by line, look at the results. |
| 20–25 | **Quiz after** | Answer 10 questions about what you just did and saw, then check them. |
| 25–30 | **Interview questions** | Pick two and answer each out loud in under two minutes. Then compare with the model answers. |
| | **Finish** | Write your two scores into the [progress table](#progress) and save your work. |

What you can rely on in every iteration:

- **The answers are at the end of the page**, in the section *Answers*, never under the question. Every answer explains why it is right and why the other options are wrong.
- **The right answers are spread over A, B, C and D at random.** The letters are drawn by a script, so there is no pattern to guess from.
- **The theory contains everything you need for both quizzes.**
- **The table *From the question banks*** at the end of the interview questions lists the questions from the three [question banks](../questions/) that you can answer after the iteration, and where on the page each answer is.
- **Everything is written in plain English, for someone with no background.** Every term is explained the first time it appears, with an example. If something is still unclear, that is a mistake in the material: fix it, or ask for it to be fixed. The full writing rules are in [CLAUDE.md](../CLAUDE.md).
- **The code you read is commented line by line.** The scripts you run say in plain words what each step does and what each setting means.

## The six kinds of iteration

| Type | What you do in the practice part |
|---|---|
| **Build** | Add one working piece to the product |
| **Lab** | Run an experiment: measure the options, compare them, and write the decision down in [docs/decisions/](../docs/decisions/) |
| **Foundations** | Build an idea from scratch, in a few lines of code, to see how it works inside. The code lives in `labs/`, not in the product |
| **Evolve** | Replace a part of the product with a better one, or undo an earlier choice, and write down why |
| **Drill** | Solve an interview-style task against the clock |
| **Review** | Practise for the interview: a design exercise, a mock interview, a story. Both quizzes cover the whole phase |

## The tracks

Each phase belongs to a track, which says which job it prepares you for:

| Track | What it is |
|---|---|
| **DE** | Data engineering |
| **AI** | AI engineering |
| **DE+AI** | Skills that both jobs share |
| **ML** | Machine learning engineering. These phases are optional; their numbers start with M |

The phases alternate between DE and AI, so that both halves of the product grow together.

## Progress

Add a row when you finish an iteration. The gap between the two scores is what you learned.

| # | Iteration | Type | Before | After | Date |
|---|---|---|---|---|---|
| 000 | [Setup and first LLM call](phase-00-llm-basics/000-setup-and-first-llm-call.md) | Build | /10 | /10 | |
| 001 | [Tokens and generation](phase-00-llm-basics/001-tokens-and-generation.md) | Lab | /10 | /10 | |

## Phases

Open a phase to see each of its iterations in detail. An iteration whose title is a link there is ready to do; the others are planned.

<!-- phases:start (written by scripts/build_roadmap.py, do not edit by hand) -->
| Stage | Phase | Track | Iterations | Written |
|---|---|---|---|---|
| 1 · Foundations | [00 · Talk to a model](phase-00-llm-basics/README.md) | AI | 000–009 | 2 of 10 |
| 1 · Foundations | [01 · The shop's database](phase-01-sql-basics/README.md) | DE | 010–019 | 0 of 10 |
| 1 · Foundations | [02 · Ask the documents](phase-02-rag-basics/README.md) | AI | 020–029 | 0 of 10 |
| 1 · Foundations | [03 · Questions in SQL](phase-03-analytics-sql/README.md) | DE | 030–040 | 0 of 11 |
| 1 · Foundations | [04 · Prove it works](phase-04-evals/README.md) | AI | 041–051 | 0 of 11 |
| 1 · Foundations | [05 · The first pipeline](phase-05-python-pipelines/README.md) | DE | 052–063 | 0 of 12 |
| 1 · Foundations | [06 · Ask the data](phase-06-text-to-sql/README.md) | AI | 064–073 | 0 of 10 |
| 1 · Foundations | [07 · Tables built for questions](phase-07-data-modeling/README.md) | DE | 074–086 | 0 of 13 |
| 2 · The core of both jobs | [08 · From chat to agent](phase-08-agents/README.md) | AI | 087–097 | 0 of 11 |
| 2 · The core of both jobs | [09 · Pipelines on a schedule](phase-09-orchestration-dbt/README.md) | DE | 098–110 | 0 of 13 |
| 2 · The core of both jobs | [10 · Better search](phase-10-retrieval/README.md) | AI | 111–123 | 0 of 13 |
| 2 · The core of both jobs | [11 · The lakehouse](phase-11-lakehouse/README.md) | DE | 124–136 | 0 of 13 |
| 2 · The core of both jobs | [12 · The agent platform](phase-12-agent-platform/README.md) | AI | 137–147 | 0 of 11 |
| 2 · The core of both jobs | [13 · Big data: Spark](phase-13-spark/README.md) | DE | 148–161 | 0 of 14 |
| 2 · The core of both jobs | [14 · Safety and security](phase-14-ai-security/README.md) | AI | 162–172 | 0 of 11 |
| 2 · The core of both jobs | [15 · Trusted data](phase-15-data-quality-governance/README.md) | DE | 173–186 | 0 of 14 |
| 3 · Production | [16 · Running it for real](phase-16-llmops/README.md) | AI | 187–197 | 0 of 11 |
| 3 · Production | [17 · Streams I: Kafka](phase-17-kafka/README.md) | DE | 198–208 | 0 of 11 |
| 3 · Production | [18 · Quality in production](phase-18-online-evals/README.md) | AI | 209–219 | 0 of 11 |
| 3 · Production | [19 · Streams II: processing and change capture](phase-19-stream-processing-cdc/README.md) | DE | 220–232 | 0 of 13 |
| 3 · Production | [20 · The product](phase-20-product/README.md) | AI | 233–243 | 0 of 11 |
| 3 · Production | [21 · Backend and distributed systems](phase-21-backend-systems/README.md) | DE+AI | 244–254 | 0 of 11 |
| 4 · Depth | [22 · Inside the model](phase-22-llm-internals/README.md) | AI | 255–266 | 0 of 12 |
| 4 · Depth | [23 · Inside the database](phase-23-database-internals/README.md) | DE | 267–274 | 0 of 8 |
| 4 · Depth | [24 · Fast and cheap](phase-24-inference/README.md) | AI | 275–286 | 0 of 12 |
| 4 · Depth | [25 · Data for AI and ML](phase-25-data-for-ai/README.md) | DE | 287–299 | 0 of 13 |
| 4 · Depth | [26 · Teaching the model](phase-26-fine-tuning/README.md) | AI | 300–313 | 0 of 14 |
| 4 · Depth | [27 · The platform at scale](phase-27-platform-at-scale/README.md) | DE | 314–323 | 0 of 10 |
| 5 · Capstone | [28 · Flywheel and capstone](phase-28-capstone/README.md) | DE+AI | 324–333 | 0 of 10 |
| 6 · Optional: machine learning engineering | [M1 · Classic machine learning](phase-m1-classic-ml/README.md) | ML | M01–M13 | 0 of 13 |
| 6 · Optional: machine learning engineering | [M2 · Deep learning](phase-m2-deep-learning/README.md) | ML | M14–M22 | 0 of 9 |
| 6 · Optional: machine learning engineering | [M3 · Recommendations, search and ads](phase-m3-recsys-search-ads/README.md) | ML | M23–M33 | 0 of 11 |
| 6 · Optional: machine learning engineering | [M4 · Experiments in depth](phase-m4-experiments/README.md) | ML | M34–M39 | 0 of 6 |
| 6 · Optional: machine learning engineering | [M5 · Training language models](phase-m5-llm-training/README.md) | ML | M40–M43 | 0 of 4 |
| 6 · Optional: machine learning engineering | [M6 · Machine learning system design](phase-m6-ml-system-design/README.md) | ML | M44–M50 | 0 of 7 |
| 6 · Optional: machine learning engineering | [M7 · Coding gym](phase-m7-coding-gym/README.md) | ML | M51–M56 | 0 of 6 |
<!-- phases:end -->
