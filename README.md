# AI Data Agent

A data platform and an AI assistant, built from scratch on our own graphics cards. It is also a course: you learn **data engineering** and **AI engineering** by building both halves of one real system, in sessions of 30 minutes.

**The product.** Orbit is a made-up company with an online marketplace and a taxi service. For Orbit we build:

- **a data platform** that collects Orbit's orders, rides and documents and turns them into tables people can trust. It has pipelines (programs that move and clean data on a schedule), a lakehouse (cheap file storage that behaves like a database), live streams of events and automatic quality checks;
- **an AI assistant** on top of it, with three skills: it answers questions from the company handbook, it answers questions about the numbers by writing database queries, and it helps customers with their orders.

Every model runs on our own server, on 8 NVIDIA V100 graphics cards. The data is real and public: a Brazilian online marketplace and New York taxi trips.

**The course.** Every iteration is one page: a quiz, a short theory, something to build, a second quiz and interview questions. Everything is written in plain English, and every new word is explained where it first appears. A complete beginner can follow it, and an experienced engineer can use the quizzes to find gaps. The plan covers three lists of 500 interview questions each, for data engineers, AI engineers and machine learning engineers.

<!-- status:start (written by scripts/build_roadmap.py, do not edit by hand) -->
> **Status:** the plan is complete, and 2 of its 390 iterations are written so far. See the [roadmap](ROADMAP.md) and the [progress table](iterations/README.md#progress).
<!-- status:end -->

## Architecture

```mermaid
flowchart TB
    people(["Customers and employees"])

    subgraph product["Product"]
        ui["Chat page"]
        api["API service<br/>login, limits, streaming"]
    end

    subgraph assistant["AI assistant"]
        agent["Agent<br/>chooses the next step"]
        guard["Safety checks"]
        memory[("Memory")]
        t1["Handbook search tool"]
        t2["Data question tool<br/>writes and runs SQL"]
        t3["Order tools<br/>look up, act with approval"]
    end

    subgraph models["Models on 8 GPUs"]
        gw["Model gateway"]
        big["Large model"]
        small["Small tuned models"]
        emb["Embedding and reranking models"]
    end

    subgraph platform["Data platform"]
        src["Sources<br/>shop database, ride events, documents"]
        ing["Ingestion<br/>batch, streaming, change capture"]
        lake[("Lakehouse<br/>bronze, silver, gold")]
        sem["Semantic layer<br/>one definition per number"]
        kb[("Knowledge base<br/>text and vectors")]
        fast[("Fast store<br/>live dashboards")]
    end

    subgraph quality["Quality loop"]
        trace["Traces and metrics"]
        evals["Evals"]
        tune["Fine-tuning"]
    end

    people --> ui
    ui --> api
    api --> agent
    agent --- guard
    agent --- memory
    agent --> gw
    gw --> big
    gw --> small
    gw --> emb
    agent --> t1
    agent --> t2
    agent --> t3
    t1 --> kb
    t2 --> sem
    sem --> lake
    t3 --> src
    src --> ing
    ing --> lake
    lake --> fast
    lake -. "documents and table descriptions" .-> kb
    agent -. "traces" .-> trace
    ui -. "feedback" .-> src
    trace --> evals
    evals --> tune
    tune -. "new small model" .-> small
```

This is where the project is going, not where it starts. [docs/architecture.md](docs/architecture.md) explains every box in plain words, the design principles, the technology choices and what happens to a question from start to finish.

| Half | What it contains |
|---|---|
| **Data platform** | Batch pipelines, live streams and change capture into a lakehouse; tested SQL models; scheduling; one definition for each business number; data quality, lineage and privacy |
| **AI assistant** | Models served on our own cards behind one gateway; search over documents; an agent with tools, memory and safety checks; evaluations that guard every change; fine-tuning on our own data; a chat page |
| **Where they meet** | The assistant answers from the platform's tables. The platform keeps the assistant's knowledge fresh. Every conversation flows back into the platform and becomes new tests and training data |

## The plan

[ROADMAP.md](ROADMAP.md) describes every iteration: what you do, the new words and the interview question it prepares you for.

<!-- plan:start (written by scripts/build_roadmap.py, do not edit by hand) -->
**334 iterations** of 30 minutes on the main path (about 167 hours): 155 for data engineering, 158 for AI engineering and 21 for skills that both jobs share. Another **56 optional** iterations (about 28 hours) are for machine learning engineering.

| Stage | What it adds | Phases | Iterations |
|---|---|---|---|
| **1 · Foundations** | Talk to a model, query a database, search documents, measure quality, write a pipeline, model data | 00–07 | 87 |
| **2 · The core of both jobs** | An agent that chooses its own steps; scheduled pipelines, a lakehouse and Spark; security and trusted data | 08–15 | 100 |
| **3 · Production** | A model gateway, live streams of events, quality measured on real traffic, a product with a chat page and a login | 16–21 | 68 |
| **4 · Depth** | The inside of a model and of a database, fast inference, data for AI, fine-tuning, platform design | 22–27 | 69 |
| **5 · Capstone** | The system improves from its own use; a final benchmark, a write-up and two mock interviews | 28 | 10 |
| **6 · Optional: machine learning engineering** | Classic models, deep learning, recommendations, experiments, the ML design round | M1–M7 | 56 |
<!-- plan:end -->

**The product is allowed to change its mind.** Many parts start as the simplest thing that works and are replaced later, when a measurement shows why: files become a lakehouse, a nightly copy becomes a live stream, hand-written steps become an agent. Some iterations are honest trials (a second scheduler, a dedicated vector database, a NoSQL database, Kubernetes), and the loser is removed again. The roadmap lists every such path in [How the product evolves](ROADMAP.md#how-the-product-evolves).

There are six kinds of iteration:

| Type | What you do |
|---|---|
| **Build** | Add one working piece to the product |
| **Lab** | Run an experiment: measure the options, compare them, write down the decision |
| **Foundations** | Build an idea from scratch, in a few lines of code, to see how it works inside |
| **Evolve** | Replace a part of the product with a better one, or undo an earlier choice |
| **Drill** | Solve an interview-style task against the clock |
| **Review** | Practise for the interview: a design exercise, a mock interview, a story |

## How an iteration works

Every iteration is one page in [iterations/](iterations/). You work through it from top to bottom:

| Minutes | Part of the page | What you do |
|---|---|---|
| 0–5 | **Quiz before** | Answer 10 questions (options A to D) from what you know now |
| 5–10 | **Theory** | Read the ideas, the key terms and the formulas |
| 10–20 | **Practice** | Run the code, read it, look at the results |
| 20–25 | **Quiz after** | Answer 10 questions about what you just did |
| 25–30 | **Interview questions** | Answer two out loud, then compare with the model answers |

All the answers are at the very end of the page, so you cannot see them by accident. The theory contains everything you need for both quizzes. All key terms are collected in the [glossary](docs/glossary.md).

## The interview question banks

The folder [questions/](questions/) holds three lists of 500 interview questions each, for data engineers, AI engineers and machine learning engineers, with an estimate of how often each question is asked. The plan gives every one of the 1,500 questions to at least one iteration, and a script refuses to build the roadmap if a question is left out. A ★ in the roadmap marks the iterations that teach the questions asked most often. [docs/coverage/](docs/coverage/README.md) shows where each question is covered.

## Quick start

You need: Linux, an NVIDIA graphics card with at least 16 GB of memory, [uv](https://docs.astral.sh/uv/) (a tool that installs Python and the libraries a project needs), and the files of the [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) model in the folder `~/models/Qwen3-8B`.

```bash
git clone https://github.com/ilia-stepanov/ai-data-agent.git
cd ai-data-agent
uv sync
uv run python scripts/check_gpu.py
CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
```

Then start with [Iteration 000](iterations/phase-00-llm-basics/000-setup-and-first-llm-call.md).

## Repository layout

```
ai-data-agent/
├── ROADMAP.md          # every iteration in one page (generated from roadmap/)
├── roadmap/            # the plan as data: stages, phases, iterations
├── questions/          # three lists of 500 interview questions
├── iterations/         # the course: one page per iteration, grouped by phase
├── src/ai_data_agent/  # the product's code (grows with the iterations)
├── scripts/            # small runnable scripts, and the tools that build and check the course
├── docs/
│   ├── architecture.md # the finished system, explained
│   ├── coverage/       # where each interview question is covered (generated)
│   ├── decisions/      # short records of why things are built the way they are
│   ├── glossary.md     # every key term from every iteration, A to Z (generated)
│   └── theory/         # your own notes, in your own words
├── CLAUDE.md           # rules for AI agents that help to write the course
└── pyproject.toml      # the libraries the project needs, managed with uv
```

More folders arrive with the phases that need them: `pipelines/`, `warehouse/`, `evals/`, `training/`, `labs/`, `infra/` and `ui/`. The full layout is in [docs/architecture.md](docs/architecture.md#target-repository-layout).

## Tools for the course itself

The plan and the pages are checked by small scripts, so that 390 iterations stay consistent:

```bash
uv run python scripts/build_roadmap.py      # rebuild ROADMAP.md, the phase pages and the coverage pages
uv run python scripts/build_glossary.py     # rebuild docs/glossary.md from the iteration pages
uv run python scripts/check_iterations.py   # check that every iteration page follows the format
uv run python scripts/check_links.py        # check the links between the pages
```

## Hardware

Developed on an NVIDIA DGX-1: 8× Tesla V100-SXM2 with 32 GB each, 2× Xeon E5-2698 v4, 512 GB of memory.

The V100 is from 2017. It cannot calculate in bf16 (a number format that newer models prefer), it needs PyTorch built for CUDA 12.x ([decision 0001](docs/decisions/0001-pytorch-cuda-12-6-for-v100.md)), and it limits how big and how fast the models can be. The design is modern even though the cards are not: every model sits behind a gateway, so moving to newer cards or to a paid service is a change of settings.

## License

[MIT](LICENSE)
