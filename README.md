# AI Data Agent

A production-grade data analyst agent, built from scratch on local GPUs.

Ask a question in plain English. The agent finds the right tables and metrics, queries a lakehouse with your permissions, checks its own work, and answers with the numbers, the SQL, a chart and its sources. Every model runs locally on 8 NVIDIA V100 GPUs.

The project is also a course. It is built in **112 iterations of 30 minutes**, each with theory, two quizzes and interview questions, to learn AI engineering and data engineering by building a real system.

> **Status:** Phase 0 in progress. Iterations 000 and 001 of 112 are ready. See the [progress log](iterations/README.md#progress) and the [roadmap](ROADMAP.md).

## Architecture

```mermaid
flowchart TB
    user(["User"])

    subgraph product["Product"]
        ui["Chat UI"]
        api["API service<br/>auth, rate limits, streaming"]
    end

    subgraph agent["Agent"]
        runtime["Agent runtime<br/>plan, act, verify, answer"]
        guard["Guardrails"]
        memory[("Memory")]
    end

    subgraph tools["Tools over MCP"]
        wh["Warehouse tool<br/>metrics and safe SQL"]
        search["Search tool"]
        sandbox["Python sandbox<br/>analysis and charts"]
    end

    subgraph retrieval["Retrieval"]
        vec[("Vector store<br/>hybrid search and reranking")]
    end

    subgraph models["Model serving on 8 V100 GPUs"]
        gw["LLM gateway"]
        main["Main LLM"]
        small["Small LLM"]
        sqlm["Fine-tuned SQL model"]
        emb["Embeddings and reranker"]
    end

    subgraph data["Data platform"]
        src["Sources<br/>files, live events, app database"]
        ing["Ingestion<br/>batch, streaming, CDC"]
        lake[("Lakehouse<br/>bronze, silver, gold")]
        sem["Semantic layer<br/>metrics"]
    end

    subgraph quality["Quality loop"]
        obs["Tracing and metrics"]
        evals["Evals"]
        train["Fine-tuning"]
    end

    user --> ui
    ui --> api
    api --> runtime
    runtime --- guard
    runtime --- memory
    runtime --> gw
    gw --> main
    gw --> small
    gw --> sqlm
    gw --> emb
    runtime --> wh
    runtime --> search
    runtime --> sandbox
    wh --> sem
    sem --> lake
    search --> vec
    src --> ing
    ing --> lake
    lake -. "table and metric docs" .-> vec
    runtime -. "traces" .-> obs
    ui -. "feedback" .-> src
    obs --> evals
    evals --> train
    train -. "new adapter" .-> sqlm
```

This is the target. [docs/architecture.md](docs/architecture.md) explains every part, the design principles, the technology choices and what happens to a question from start to finish.

| Part | What it does |
|---|---|
| **Data platform** | Batch, streaming and change-data-capture ingestion into an Iceberg lakehouse, with dbt models, data quality tests, orchestration and a semantic layer |
| **Model serving** | A main LLM, a small fast LLM, an embedding model, a reranker and a fine-tuned SQL model, all behind one gateway |
| **Agent** | A state machine with tools over MCP, a code sandbox, memory, verification, guardrails and per-user access control |
| **Retrieval** | Hybrid search with reranking over the schema, metric definitions, verified past queries and documentation |
| **Quality loop** | Evals that gate every change, tracing, dashboards, security tests, and feedback that becomes new eval and training data |
| **Training** | LoRA fine-tuning across several GPUs, on data the system produces itself |
| **Product** | A streaming API, a chat UI, containers and CI/CD |

## Roadmap

[ROADMAP.md](ROADMAP.md) describes all 112 iterations: the goal, the key terms and the interview question each one covers.

| Phase | Iterations | Theme |
|---|---|---|
| 0 | 000–010 | LLM inference: GPUs, tokens, attention, serving, quantization, batching |
| 1 | 011–019 | LLM application basics: client, prompts, structured output, tools, agent loop, tracing |
| 2 | 020–035 | Data platform: ingestion, Parquet, Iceberg, dbt, data quality, orchestration, Spark |
| 3 | 036–045 | Text-to-SQL agent and its evals |
| 4 | 046–058 | Retrieval: embeddings, vector search, hybrid search, reranking, RAG |
| 5 | 059–072 | Agent engineering: MCP, state, sandbox, memory, guardrails, security |
| 6 | 073–081 | Streaming: Kafka, stream processing, change data capture |
| 7 | 082–093 | Production: API, UI, Docker, monitoring, load tests, CI/CD, Kubernetes |
| 8 | 094–103 | Fine-tuning: training loop, LoRA, multi-GPU training, distillation |
| 9 | 104–111 | Flywheel and capstone: feedback loop, A/B tests, drift, final benchmark |

Not every iteration adds to the product. There are four kinds:

| Type | What it is |
|---|---|
| **Build** | Adds one working piece to the system |
| **Lab** | An experiment: measure options and record a decision |
| **Foundations** | Build a concept from scratch, such as attention or LoRA, to understand it |
| **Review** | A system-design exercise or mock interview |

## How the learning works

Every iteration is a folder in [`iterations/`](iterations/) with five files, done in this order:

| Minutes | File | Purpose |
|---|---|---|
| 0–5 | `quiz-before.md` | 10 questions (A–D) to test what you know before you start |
| 5–10 | `theory.md` | The concepts, key terms and formulas you need |
| 10–20 | `README.md` | The steps: what to run and what to look for |
| 20–25 | `quiz-after.md` | 10 questions (A–D) on what you just did |
| 25–30 | `interview-questions.md` | Interview questions this iteration prepares you for, with model answers |

All key terms are collected in the [glossary](docs/glossary.md).

## Quick start

Requirements: Linux, an NVIDIA GPU with 16 GB or more of memory, [uv](https://docs.astral.sh/uv/), and the [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) weights in `~/models/Qwen3-8B`.

```bash
git clone https://github.com/ilia-stepanov/ai-data-agent.git
cd ai-data-agent
uv sync
uv run python scripts/check_gpu.py
CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
```

Then start with [Iteration 000](iterations/phase-0-llm-inference/000-setup-and-first-llm-call/).

## Repository layout

```
ai-data-agent/
├── CLAUDE.md          # rules for AI agents: write so anyone can follow
├── ROADMAP.md         # every iteration, described
├── iterations/        # learning material, grouped by phase
├── src/ai_data_agent/ # the product's code (grows each iteration)
├── scripts/           # small runnable scripts
├── docs/
│   ├── architecture.md # the target system and its design principles
│   ├── decisions/      # short records of why things are built the way they are
│   ├── glossary.md     # every key term from every iteration, A to Z
│   └── theory/         # your own notes, in your own words
└── pyproject.toml     # dependencies, managed with uv
```

More folders arrive with the phases that need them: `pipelines/`, `warehouse/`, `evals/`, `training/`, `labs/`, `infra/` and `ui/`. The full target layout is in [docs/architecture.md](docs/architecture.md#target-repository-layout).

## Hardware

Developed on an NVIDIA DGX-1: 8× Tesla V100-SXM2 32 GB, 2× Xeon E5-2698 v4, 512 GB RAM.

The V100 is from 2017. It has no bf16 support, needs PyTorch built for CUDA 12.x ([decision 0001](docs/decisions/0001-pytorch-cuda-12-6-for-v100.md)), and limits model size and speed. The architecture is current even though the hardware is not: every model sits behind a gateway, so moving to newer GPUs or a cloud API is a configuration change.

## License

[MIT](LICENSE)
