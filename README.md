# AI Data Agent

A data analyst agent that answers questions about data in plain English, running on a **local LLM** on NVIDIA V100 GPUs.

It is built in public, in **30-minute iterations**, as a hands-on way to learn AI engineering and data engineering. Each iteration adds one working piece and comes with quizzes and interview questions.

> **Status:** Iteration 00 of 24, environment and first LLM call. See [progress](iterations/README.md#progress).

## What it will do

Ask *"Which hour of the day has the highest average taxi tip?"* and the agent will:

1. Look up the relevant tables in the data documentation (**RAG**)
2. Write and run a SQL query on the warehouse (**tool use**)
3. Check the result and answer in plain English (**agent loop**)

```mermaid
flowchart LR
    U[User question] --> A[Agent loop]
    A <--> L[Local LLM<br/>Qwen3 on V100]
    A --> S[SQL tool]
    A --> R[Docs search tool]
    S --> W[(DuckDB warehouse)]
    R --> V[(Vector store)]
    P[Data pipeline<br/>ingest, clean, model] --> W
```

## How the learning works

Every iteration is a folder in [`iterations/`](iterations/) with:

| File | Purpose |
|---|---|
| `quiz-before.md` | 10 questions (A–D) to test what you know before you start |
| `theory.md` | The concepts, key terms and formulas you need for this iteration |
| `README.md` | The build steps: what to run and what to look for |
| `quiz-after.md` | 10 questions (A–D) on what you just built |
| `interview-questions.md` | Real interview questions this iteration prepares you for, with model answers |

## Skills covered

| AI engineering | Data engineering |
|---|---|
| LLM inference, GPU memory, quantization | Ingestion, Parquet, columnar storage |
| Serving (OpenAI-compatible API) | Warehousing with DuckDB, SQL |
| Function calling and agent loops | Data modeling with dbt, star schema |
| Embeddings and RAG | Data quality tests |
| Evaluation and tracing | Orchestration |
| Fine-tuning with LoRA | Docker, CI |

## Quick start

Requirements: Linux, an NVIDIA GPU with 16 GB+ of memory, [uv](https://docs.astral.sh/uv/), and the [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) weights in `~/models/Qwen3-8B`.

```bash
git clone https://github.com/ilia-stepanov/ai-data-agent.git
cd ai-data-agent
uv sync
uv run python scripts/check_gpu.py
CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
```

## Repository layout

```
ai-data-agent/
├── iterations/        # one folder per 30-minute iteration: steps, quizzes, interview questions
├── src/ai_data_agent/ # the agent's code (grows each iteration)
├── scripts/           # small runnable scripts
├── docs/
│   ├── glossary.md    # every key term from every iteration, A to Z
│   ├── theory/        # your own notes, in your own words
│   └── decisions/     # short records of why things are built the way they are
└── pyproject.toml     # dependencies, managed with uv
```

## Hardware

Developed on an NVIDIA DGX-1: 8× Tesla V100-SXM2 32 GB, 2× Xeon E5-2698 v4, 512 GB RAM. The V100 has no bf16 support and needs PyTorch built for CUDA 12.x. See [decision 0001](docs/decisions/0001-pytorch-cuda-12-6-for-v100.md).

## License

[MIT](LICENSE)
