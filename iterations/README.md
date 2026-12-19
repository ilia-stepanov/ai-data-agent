# Iterations

The project grows in **30-minute iterations**. Each one adds one working piece to the agent and teaches the theory behind it.

All key terms from every iteration are collected in the [glossary](../docs/glossary.md), for interview revision.

## How an iteration works

| Minutes | Step | File |
|---|---|---|
| 0–5 | **Quiz before.** Answer from what you already know. Write your answers down, then check them. | `quiz-before.md` |
| 5–10 | **Theory.** Read the concepts and key terms, focusing on the questions you got wrong. | `theory.md` |
| 10–20 | **Build.** Follow the steps, run the code, read it line by line. | `README.md` |
| 20–25 | **Quiz after.** About what you just built and saw. | `quiz-after.md` |
| 25–30 | **Interview practice.** Answer two questions out loud, then compare with the model answer. | `interview-questions.md` |

Every quiz has 10 questions with answers A to D. All answers, with explanations, are in one section at the end of each quiz.

Record both scores in the table below. The gap between them is what you learned.

## Progress

| # | Iteration | Topic | Before | After | Done |
|---|---|---|---|---|---|
| 00 | [Setup and first LLM call](00-setup-and-first-llm-call/) | GPUs, VRAM, precision, tokens | /10 | /10 | ☐ |
| 01 | Tokens and generation | Tokenizers, sampling, chat templates | | | ☐ |
| 02 | Serve the LLM as an API | OpenAI-compatible server, vLLM vs llama.cpp | | | ☐ |
| 03 | LLM client module | Config, retries, typed responses | | | ☐ |
| 04 | First tool | Function calling, JSON schemas | | | ☐ |
| 05 | The agent loop | ReAct, stop conditions, by hand with no framework | | | ☐ |
| 06 | Get the data | Ingestion, Parquet, idempotent downloads | | | ☐ |
| 07 | DuckDB warehouse | Columnar storage, SQL, window functions | | | ☐ |
| 08 | SQL tool | Text-to-SQL, read-only safety | | | ☐ |
| 09 | Data modeling | dbt, star schema, facts and dimensions | | | ☐ |
| 10 | Data quality | Tests, contracts, failing loudly | | | ☐ |
| 11 | Orchestration | Dagster or Airflow, scheduling, backfills | | | ☐ |
| 12 | Embeddings | Vector similarity, embedding models | | | ☐ |
| 13 | Vector store | Qdrant or pgvector, indexes (HNSW) | | | ☐ |
| 14 | RAG tool | Chunking, hybrid search, reranking | | | ☐ |
| 15 | Eval set | Golden questions, what to measure | | | ☐ |
| 16 | Eval runner | Scoring, LLM-as-judge | | | ☐ |
| 17 | Tracing | Observability with Langfuse or Phoenix | | | ☐ |
| 18 | API service | FastAPI, streaming responses | | | ☐ |
| 19 | Docker | Images, docker compose | | | ☐ |
| 20 | CI | GitHub Actions, tests, linting | | | ☐ |
| 21 | UI | Streamlit chat front end | | | ☐ |
| 22 | Serving benchmark | Latency, throughput, batching | | | ☐ |
| 23 | Fine-tuning | LoRA on text-to-SQL, compare with the base model | | | ☐ |

The list after Iteration 00 is a plan, and it will change as we go.
