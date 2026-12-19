# Architecture

This page describes the system that the course builds, as it looks when it is finished. The [roadmap](../ROADMAP.md) says in which iteration each part arrives. Its section [How the product evolves](../ROADMAP.md#how-the-product-evolves) shows the path each part takes to get here, because almost nothing starts in its final form.

Many words on this page will be new. Each one is explained in a few words where it first appears, and taught properly in an iteration of its own.

## What we are building

**Orbit** is a made-up company with one app that does two things: an online marketplace and taxi rides. For Orbit we build two things at the same time, and both matter equally:

1. **A data platform.** This is the data engineering half. It collects Orbit's orders, rides and documents, cleans them, and turns them into tables that people and programs can trust.
2. **An AI assistant.** This is the AI engineering half. It sits on top of the platform and has three skills:
   - **Handbook questions.** "How many days do I have to return an item?" The assistant finds the right page of the company handbook and answers from it.
   - **Data questions.** "How many orders arrived late last month?" The assistant writes a database query, runs it and explains the result.
   - **Customer support.** "Where is my order?" The assistant looks the order up, reads the rules and answers within them. Anything risky, such as a refund, needs a person's approval first.

The data is real and public: orders and customer reviews from a Brazilian marketplace (the Olist dataset) for the shop, and New York taxi trips for the rides. A small program, the simulator, replays them as if they were happening right now. The company and its handbook are invented.

Every model runs on our own server, on eight graphics cards (**GPUs**) of the type NVIDIA V100.

A third, **optional** part adds classic machine learning: for example, predicting which deliveries will be late and recommending products. It is there for machine learning engineering interviews and can be skipped.

## The big picture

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

Read it from the top: a person types a question into the chat page. The API service passes it to the agent. The agent asks a model what to do, uses one of its tools, and the tools get their facts from the data platform. The dotted arrows are the slow loops that make the system better over time.

## The data platform, part by part

- **Sources: where data is born.**
  - The shop's own database, PostgreSQL. It is built for many small, fast changes: take an order, lower a stock count.
  - A live stream of **events** from rides and orders. An event is a small record of one thing that happened, such as "ride 123 started at 14:02".
  - Documents: the company handbook and customer reviews.
  - The assistant itself: its conversations and the feedback people give.
- **Ingestion: bringing data in.** There are three ways, because sources differ.
  - **Batch:** a job that runs on a schedule and copies, for example, one day of files.
  - **Streaming:** events flow in one by one through **Kafka**, a system that stores streams of events and delivers them to every program that wants them.
  - **Change data capture:** reading the database's own journal of changes, so that every new, changed and deleted row arrives within seconds. The tool is **Debezium**.
- **The lakehouse: where analytical data lives.** The data is kept as **Parquet** files (a file format that stores a table column by column, which makes adding up one column very fast). The files lie on **object storage**, which is cheap storage for huge numbers of files; ours is **MinIO**, a program that behaves like cloud storage on our own server. **Apache Iceberg**, a **table format**, turns those plain files into real tables: changes are safe, old versions are kept, and a table can be taken back in time. There are three layers:
  - **bronze:** raw data, exactly as it arrived;
  - **silver:** cleaned and checked;
  - **gold:** tables shaped for questions, as a **star schema** (one central table of events, with tables of descriptions around it).
- **Engines: the programs that do the calculating.** **DuckDB** (a fast database that runs inside one program) for work that fits on one machine. **Spark** (an engine that spreads work over many machines) for the big jobs. **Trino** (an engine that runs one query on many machines) for quick questions on big tables. A stream processing engine keeps live numbers up to date.
- **Transformations.** The SQL that turns bronze into silver and gold is written as **dbt** models. dbt is a tool that runs SQL files in the right order and tests the results.
- **Orchestration.** **Airflow** is the scheduler: it starts each job at the right time and in the right order, tries again when one fails, and raises an alarm when it gives up.
- **The semantic layer.** One agreed definition, in code, of each business number such as "revenue" or "late delivery". Every report and the assistant use the same one.
- **The fast store.** **ClickHouse**, a database built to add up billions of rows quickly, for dashboards that must answer in under a second.
- **Quality and governance.** Automatic checks on every table. **Data contracts**: written promises about what a table contains, agreed with the team that produces it. **Lineage**: a map of which table was made from which. Protection of personal data, and deleting a person's data when they ask.
- **The knowledge pipeline.** The platform also prepares what the assistant knows. It cuts documents into pieces, turns each piece into a **vector** (a list of numbers that captures the meaning of a text), and updates the index within minutes when a document changes or is deleted.

## The AI assistant, part by part

- **Models.** A large general model for the hard steps. Small models tuned on our own data for narrow tasks. An **embedding model**, which turns text into vectors, and a **reranking model**, which reorders search results by how well they answer the question. They are served by **vLLM**, an **inference engine**: a program built to answer many requests at once on the same GPUs.
- **The gateway.** One door that every model call passes through. It adds limits, **fallbacks** (a second model to use when the first one fails), caching, a budget for each team, and a record of every call. The applications no longer care which model answers or where it runs.
- **The agent.** The program around the model that decides the next step: answer, search, run a query, or ask the user. We write our own loop first. Later we try a framework (LangGraph) and a team of several agents, and keep only what wins the measurement.
- **Tools.** The things the agent can do: search the handbook, ask the data, look up an order, run a piece of Python in a sealed box (a **sandbox**). The tools are offered over **MCP** (Model Context Protocol), a standard that lets any AI application use them.
- **Search**, also called **retrieval**. Keyword search and search by meaning work together (**hybrid search**), and a reranking model orders the results. The vectors live in PostgreSQL with the **pgvector** extension. A dedicated vector database, Qdrant, is tried and measured against it.
- **Data questions**, also called **text-to-SQL**. The model writes SQL from a question. To do that well it is shown descriptions of the tables, solved examples that fit the question, and the definitions from the semantic layer. Code checks every query, and the query runs with rights that allow reading only.
- **Memory and state.** Summaries of old messages, memory that lasts across conversations, and the state of a run saved after every step, so that a restart loses nothing.
- **Safety.** Checks on what goes in and what comes out. Personal data removed from prompts and logs. The smallest possible rights for every tool. A person's approval before a risky action. A set of attacks that runs automatically with every change.
- **Evals** (short for evaluations). A fixed set of questions with known right answers, called a **golden set**. Scores for the search and for the answers. A **gate** that stops a change which makes the scores worse. Experiments on real traffic.
- **The product.** An **API** (the door through which other programs talk to the assistant), a chat page with a login, answers that appear while they are being written, sources you can click, charts, and voice.

## Where the two halves meet

This is the reason to build both halves in one project:

1. **The assistant asks the platform.** Data questions are answered from the gold tables, through the semantic layer.
2. **The platform feeds the assistant.** The knowledge base is built and kept fresh by pipelines, with the same schedules, tests and quality checks as any other table.
3. **The assistant feeds the platform.** Every conversation, every **trace** (the recorded steps of one request) and every piece of feedback flows back into the lakehouse. There the bad answers become new exam questions and the good ones become training examples. This loop is called the **flywheel**: the system gets better because it is used.

## Design principles

These are the habits that separate a system you can rely on from a demo. Each one is something to say in an interview, with this project as the example.

1. **Nothing changes without a number.** Every change to a prompt, a model or a pipeline is measured on a fixed set of questions before it is kept.
2. **Start simple and replace later.** Each part begins as the simplest thing that works. It is replaced only when a measurement shows why, and the reason is written down in [decisions/](decisions/). Going back to the old way is allowed when the new way loses.
3. **The model is a replaceable part.** All model calls go through one gateway. Changing the model, or moving to newer hardware or to a paid service, is a change of settings, not of code.
4. **Safety is enforced by systems, not by prompts.** The database decides what a user may read. Code checks every query. A sentence in a prompt that says "do not do X" is never the only protection.
5. **Everything a tool returns is untrusted.** A document or a query result can contain text that looks like an instruction. The agent treats it as data.
6. **A number is defined once.** "Revenue" is defined in the semantic layer, and both the reports and the assistant ask for it by name.
7. **A pipeline can be run again safely.** Raw data is never changed. Running any step twice gives the same result as running it once. The word for this is **idempotent**.
8. **Every request leaves a trace.** Each model call, tool call and search is recorded, so that any answer can be explained afterwards.
9. **The system learns from its own use.** Feedback and traces flow back into the data platform and become new tests and new training data.
10. **One command starts it.** Versions are fixed, every service runs in a **container** (a sealed box that holds a program and everything it needs), and anybody who downloads the project can run it.

## The life of a question

What happens when an employee asks "How many orders arrived late last month?":

```mermaid
sequenceDiagram
    actor U as User
    participant API as API service
    participant G as Safety checks
    participant A as Agent
    participant R as Search
    participant L as Model gateway
    participant T as Data question tool
    participant W as Data platform

    U->>API: question
    API->>G: check the question
    G-->>API: ok
    API->>A: start a run, a trace begins
    A->>R: find the tables, the definitions and similar solved questions
    R-->>A: context
    A->>L: what is the next step?
    L-->>A: call the data question tool
    A->>T: question and context
    T->>W: checked query, read-only rights
    W-->>T: rows
    T-->>A: a table, or an error to repair
    A->>L: write the answer from this table
    L-->>A: answer
    A->>G: check the answer
    G-->>A: ok
    A-->>API: answer, query, chart, sources
    API-->>U: the answer appears word by word
```

## The eight GPUs

The server is an NVIDIA DGX-1 with eight V100 cards of 32 GB each. Cards 0 to 3 are joined by fast links to each other, and so are cards 4 to 7. This is the plan we start from. The iterations *One model on several cards* and *Load test and capacity* check it with measurements and may change it.

| Cards | Used for | Why |
|---|---|---|
| 0–3 | The large model, split over up to four cards | These four share fast links, which a split model needs |
| 4 | Small models: the tuned ones, and the model behind the safety checks | Short requests that must be quick |
| 5 | The embedding model and the reranking model | Small models with very many requests |
| 6–7 | Training, evals and experiments | Kept free, so that an experiment never slows down the assistant |

**A limit worth stating:** the V100 is from 2017. It limits how big and how fast the models can be, and it cannot calculate in bf16, a number format that newer models prefer. The design is modern even though the cards are not. Because every model sits behind the gateway, moving to newer cards or to a paid service changes settings, not code.

## Technology choices

The first column of tools is where the product ends up. The last column is for interviews: know what else exists, and when you would choose it. Where the plan compares tools in an iteration, the title of that iteration is given.

### Data platform

| Part | What we use | Compared with, or good to know |
|---|---|---|
| The shop's database | PostgreSQL | MySQL |
| Files and storage | Parquet files on MinIO | Amazon S3, Google Cloud Storage, Azure Blob Storage |
| Table format | Apache Iceberg | Delta Lake and Apache Hudi, in *Iceberg, Delta Lake and Hudi* |
| Work on one machine | DuckDB | pandas and Polars, in *pandas, Polars and DuckDB* |
| Work on many machines | Spark | Small jobs move back to DuckDB in *Do we need Spark at all?* |
| Quick questions on big tables | Trino | Snowflake, BigQuery, Databricks SQL |
| Transformations | dbt | SQL inside Python scripts, which is where we start |
| Orchestration | Airflow | cron and our own scheduler first; Dagster and Prefect in *A second opinion: Dagster and Prefect* |
| Event streaming | Apache Kafka | Queues such as RabbitMQ, in *A log or a queue?* |
| Stream processing | Chosen by measurement | *Flink, Spark Structured Streaming or Kafka Streams?* |
| Change data capture | Debezium | Fivetran, Airbyte |
| Fast store for dashboards | ClickHouse | Apache Druid, Apache Pinot |
| Lineage | OpenLineage | DataHub, Unity Catalog |
| Cache and fast key-value store | Redis, after building our own | Memcached, Valkey |
| Chat history | PostgreSQL | MongoDB, in *SQL or NoSQL? Chat history three ways* |

### AI assistant

| Part | What we use | Compared with, or good to know |
|---|---|---|
| Model server | vLLM | Plain `transformers` code, which is where we start; llama.cpp, Ollama, TGI |
| Models | Qwen3-8B at the start, chosen again by measurement later | Any open model that fits on the cards; paid services through the gateway |
| Gateway | One small service in front of all models | LiteLLM, Portkey, Kong AI Gateway |
| Exact output formats | Pydantic schemas with constrained decoding | Instructor, Outlines |
| Vector storage | PostgreSQL with pgvector | Qdrant, in *pgvector or a vector database?*; Milvus, Weaviate |
| Agent | Our own loop | LangGraph, in *Our own loop or a framework?*; Pydantic AI, OpenAI Agents SDK, Claude Agent SDK |
| Tool protocol | MCP | Plain function calling, which is where we start |
| Tracing | OpenTelemetry | Langfuse, Arize Phoenix, LangSmith |
| Record of trained models | MLflow | Weights & Biases |
| Fine-tuning | LoRA, on one card and on several | Full fine-tuning, distillation |
| API | FastAPI with streaming answers | gRPC, WebSocket |
| Starting everything | Docker Compose | Kubernetes, in *Kubernetes in one evening* |

Tools are confirmed when we reach them, because versions change and not every tool supports the V100.

## Target repository layout

Folders appear when the first iteration needs them. This is the layout at the end:

```
ai-data-agent/
├── ROADMAP.md            # every iteration in one page (generated)
├── roadmap/              # the plan as data: stages, phases, iterations
├── questions/            # three banks of interview questions
├── iterations/           # the course: one page per iteration, grouped by phase
├── src/ai_data_agent/    # the assistant
│   ├── llm/              # the model client, exact output formats, the gateway
│   ├── agent/            # the agent loop, state, memory, safety checks
│   ├── tools/            # MCP servers: handbook search, data questions, orders, sandbox
│   ├── retrieval/        # chunking, hybrid search, reranking
│   ├── api/              # the API service
│   └── observability/    # tracing and metrics
├── pipelines/            # ingestion, stream consumers, Airflow DAGs, the knowledge pipeline
├── warehouse/            # the dbt project: models, tests, definitions of numbers
├── evals/                # golden sets, graders, the eval harness, reports
├── training/             # training data and fine-tuning
├── labs/                 # experiments and from-scratch builds that are not part of the product
├── infra/                # Compose files, dashboards, Kubernetes and infrastructure files
├── ui/                   # the chat page
├── tests/                # automatic tests
├── scripts/              # small runnable scripts, and the tools that build and check the course
└── docs/                 # this page, decisions, question coverage, the glossary, your notes
```
