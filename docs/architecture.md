# Architecture

This is the system the project builds towards. The [roadmap](../ROADMAP.md) says in which iteration each part arrives.

**What it is:** a data analyst agent for a company's data. A user asks a question in plain English. The agent finds the right tables and metric definitions, queries the lakehouse with that user's permissions, checks its own work, and answers with the numbers, the SQL, a chart and its sources. Every model it uses runs on local GPUs.

## Design principles

These are the practices that separate a production system from a demo. Each one is something to say in an interview, with this project as the example.

1. **Nothing changes without a number.** Every prompt, model or pipeline change is measured on an eval set before it is kept. Evals run on every pull request.
2. **The model is a replaceable part.** All model calls go through one gateway with an OpenAI-compatible API. Swapping a model, or moving to newer hardware or a cloud API, is a configuration change.
3. **Security is enforced by systems, not by prompts.** The database decides what a user may read. SQL is parsed and checked by code. A prompt that says "do not do X" is never the only protection.
4. **Everything a tool returns is untrusted data.** Text from documents and query results can contain instructions. The agent treats it as data, and guardrails check it.
5. **Metrics are defined once.** "Revenue" is defined in the semantic layer, and the agent asks for it by name. It writes raw SQL only when no metric fits.
6. **Pipelines are idempotent and replayable.** Raw data is never modified. Any step can be run again and gives the same result.
7. **Every request leaves a trace.** Each model call, tool call and retrieval is recorded, so any answer can be explained afterwards.
8. **The system learns from its own use.** Feedback and traces flow back into the lakehouse and become new eval cases and training data.
9. **Simple first.** One agent, one pipeline, one model, until an eval shows that more is needed. Each added piece of complexity has a recorded reason in [decisions/](decisions/).
10. **One command starts it.** Versions are pinned, services are containerized, and CI rebuilds everything from scratch.

## Overview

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

## The seven parts

### 1. Data platform

A lakehouse built the way a data engineering team would build one.

- **Sources.** NYC taxi trip records as monthly Parquet files (batch). A simulated stream of live trip events. The application's own Postgres database: users, conversations, feedback. Data dictionary PDFs for retrieval.
- **Ingestion.** Three paths: scheduled batch loads, a streaming consumer, and change data capture from Postgres. All land in the bronze layer and can be replayed.
- **Lakehouse.** Apache Iceberg tables on S3-compatible object storage, registered in a catalog. Three layers: **bronze** (raw, as received), **silver** (cleaned, typed, deduplicated), **gold** (a star schema ready for analysis).
- **Transformations.** dbt models, with tests and contracts on every model. Bad rows go to quarantine instead of into reports.
- **Orchestration.** Dagster runs everything as partitioned assets, with schedules, retries and backfills.
- **Semantic layer.** Metrics and dimensions defined once and queried by name.
- **Documentation and lineage.** Every table and column is described. These descriptions are also what the agent retrieves.

### 2. Model serving

All eight GPUs, used deliberately. The plan below is confirmed or changed by the lab in Iteration 009.

| GPUs | Role | Why here |
|---|---|---|
| 0–3 | Main LLM, split across four GPUs (128 GB) | These four share NVLink and one CPU socket |
| 4 | Small, fast LLM for guardrails and routing, plus the fine-tuned SQL adapter | Low latency for short calls |
| 5 | Embedding model and reranker | Small models, many requests |
| 6–7 | Training, evals and experiments | Kept free so experiments never slow down serving |

During the multi-GPU training labs, GPUs 4–7 are all used for training and the small models pause.

- **Inference engine:** chosen by benchmark in Iteration 006. It must support the V100 and expose an OpenAI-compatible API.
- **Gateway:** one endpoint for every model, with aliases (`main`, `fast`, `sql`), fallbacks, API keys, rate limits and usage logs.
- **Structured output:** constrained decoding against a JSON schema, so tool calls and plans always parse.

**A limit worth stating:** the V100 is from 2017. It caps model size and speed, and it has no bf16. The architecture is current; the hardware is not. Because every model sits behind the gateway, moving to newer GPUs or a cloud API later changes configuration, not code.

### 3. Agent

- **Runtime.** A small state machine written for this project: understand, plan, act, verify, answer. State is typed and saved after each step, so a run can be resumed or replayed.
- **Tools over MCP.** The warehouse, search and sandbox tools are Model Context Protocol servers. Any MCP client can use them, not only this agent.
- **Warehouse tool.** Tries the semantic layer first. For raw SQL it parses the query, allows only SELECT, adds a row limit and a timeout, estimates the cost, and runs it with the user's own database role.
- **Sandbox.** Model-written Python runs in a container with no network and tight limits, for statistics and charts.
- **Context engineering.** Each part of the prompt has a token budget. Large results are truncated, old turns are compacted, and the prompt starts with a stable prefix so the model's cache is reused.
- **Memory.** Conversation history, plus long-term memory of user preferences and facts learned about the data.
- **Verification.** Before answering, a verifier checks that the query answers the question and that every number in the answer comes from a result.
- **Guardrails and access control.** Input and output checks by a small model and by fixed rules. Permissions are enforced by the database with row-level and column-level security.
- **Human in the loop.** The agent asks when a question is ambiguous and requests approval before an expensive query.

### 4. Retrieval

What gets indexed: table and column descriptions, metric definitions, a library of verified question-and-SQL pairs, and the documentation.

How it is searched: keyword search and vector search together, fused, then reranked by a cross-encoder. The results become the agent's context: the relevant schema, the right metric, and similar solved examples.

Retrieval has its own eval set, so a bad answer can be traced to "did not find it" or "found it and still got it wrong".

### 5. Quality loop

- **Offline evals.** A golden set of questions with verified SQL and answers. Scores: execution accuracy, answer correctness by a calibrated LLM judge, retrieval recall, tool-call accuracy, steps, latency and tokens.
- **CI gate.** A small eval runs on every pull request and blocks a drop in accuracy.
- **Tracing.** OpenTelemetry spans for every step, viewed in a tracing UI.
- **Metrics.** Request rate, errors, latency percentiles, time to first token, tokens per second, queue length, and GPU use, memory and temperature.
- **Online.** A judge scores a sample of production traces. New prompts are tested on a share of traffic.
- **Security tests.** A suite of attacks (prompt injection, data extraction, runaway queries) runs like any other test.

### 6. Training

Training data comes from the system itself: golden examples, verified synthetic questions, and corrected production traces. A small model is fine-tuned with LoRA for SQL writing, trained across several GPUs, compared with the large model on the same evals, and served behind the gateway only if it wins on quality for its cost.

### 7. Product

An API that streams tokens and agent events, with authentication, rate limits and budgets per user. A chat UI that shows the answer, the SQL, a table, a chart, the sources and feedback buttons. Containers for every service, one Compose file for the whole stack, and CI/CD that tests, evaluates and builds on every change.

## The life of a question

```mermaid
sequenceDiagram
    actor U as User
    participant API as API service
    participant G as Guardrails
    participant A as Agent runtime
    participant R as Retrieval
    participant L as LLM gateway
    participant T as Warehouse tool
    participant V as Verifier

    U->>API: question
    API->>G: check the input
    G-->>API: ok
    API->>A: start a run, a trace begins
    A->>R: find tables, metrics and similar queries
    R-->>A: context
    A->>L: plan with this context
    L-->>A: tool call, a metric query or SQL
    A->>T: run it as this user
    T-->>A: rows, or an error to fix
    A->>L: write the answer
    L-->>A: draft answer
    A->>V: is every number grounded in a result?
    V-->>A: pass
    A-->>API: answer, SQL, chart, sources
    API-->>U: streamed response
```

## The flywheel

The part that makes the system improve with use:

1. A user rates an answer or corrects the SQL.
2. The feedback is stored in Postgres with the trace ID.
3. Change data capture streams it into the lakehouse.
4. Failures become new eval cases. Corrected examples become training data.
5. The next prompt change or fine-tune is measured against those cases.

## Technology choices

Tools are confirmed when we reach them, because versions and V100 support change. The "alternatives" column is for interviews: know what else exists and when you would pick it.

| Part | Choice | Alternatives to know |
|---|---|---|
| Inference engine | Decided in Iteration 006 | vLLM, llama.cpp, TGI, TensorRT-LLM, SGLang, Ollama |
| Models | Decided in Iteration 009 | Any open-weight model that fits; cloud APIs through the gateway |
| LLM gateway | LiteLLM | Portkey, Kong AI Gateway, a custom proxy |
| Agent runtime | Written for this project | LangGraph, Pydantic AI, OpenAI Agents SDK, Claude Agent SDK |
| Tool protocol | Model Context Protocol | Plain function calling |
| Structured output | Constrained decoding with Pydantic | Instructor, Outlines |
| Vector store | Qdrant | pgvector, Milvus, Weaviate, OpenSearch |
| Object storage | S3-compatible store | Amazon S3, Google Cloud Storage, Azure Blob |
| Table format | Apache Iceberg | Delta Lake, Apache Hudi, DuckLake |
| Query engine | DuckDB | Trino, Spark SQL, ClickHouse, Snowflake, BigQuery |
| Transformations | dbt | SQLMesh, Spark jobs |
| Orchestration | Dagster | Airflow (Iteration 080), Prefect |
| Data quality | dbt tests and contracts | Great Expectations, Soda |
| Streaming | Redpanda (Kafka API) | Apache Kafka, Kinesis, Pulsar |
| Stream processing | Flink SQL | Spark Structured Streaming, Kafka Streams |
| Change data capture | Debezium | Fivetran, Airbyte |
| Application database | PostgreSQL | MySQL |
| Semantic layer | dbt semantic models (MetricFlow) | Cube, LookML |
| Tracing | OpenTelemetry with Langfuse | Arize Phoenix, LangSmith |
| Metrics | Prometheus and Grafana | Datadog |
| Experiment tracking | MLflow | Weights & Biases |
| Fine-tuning | PEFT (LoRA) with PyTorch DDP | Unsloth, Axolotl, full fine-tuning |
| API | FastAPI with server-sent events | gRPC, WebSocket |
| Packaging | Docker Compose | Kubernetes (Iteration 092), Helm |
| CI/CD | GitHub Actions | GitLab CI, Jenkins |

## Target repository layout

```
ai-data-agent/
├── ROADMAP.md            # every iteration, described
├── iterations/           # learning material: quizzes, theory, steps, interview questions
├── src/ai_data_agent/    # the product
│   ├── llm/              # client, structured output, gateway settings
│   ├── agent/            # runtime, state, memory, verification, guardrails
│   ├── tools/            # MCP servers: warehouse, search, sandbox
│   ├── retrieval/        # ingestion, chunking, hybrid search, reranking
│   ├── api/              # the API service
│   └── observability/    # tracing and metrics
├── pipelines/            # ingestion, streaming consumers, orchestration
├── warehouse/            # dbt project: staging, marts, metrics, tests
├── evals/                # datasets, graders, harness, reports
├── training/             # training data, fine-tuning, distributed training
├── labs/                 # experiments and from-scratch builds, not part of the product
├── infra/                # Compose files, dashboards, Kubernetes manifests
├── ui/                   # chat front end
├── tests/                # unit and integration tests
└── docs/                 # this file, decisions, glossary, your notes
```
