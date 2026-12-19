# Roadmap

The full plan: 112 iterations of 30 minutes each, in 10 phases. That is about 56 hours of focused work.

Each iteration is described below: what it is for, the key terms it teaches, and an interview question it prepares you for. The target system is described in [docs/architecture.md](docs/architecture.md).

The plan will change as we learn. Tool choices marked "decided in a lab" are made by measuring on this server, and each decision is recorded in [docs/decisions/](docs/decisions/).

## Four kinds of iteration

| Type | What it is | Changes the product? |
|---|---|---|
| **Build** | Adds one working piece to the system | Yes |
| **Lab** | An experiment: measure options, compare them, record a decision | Sometimes |
| **Foundations** | Build a concept from scratch (attention, LoRA, HNSW) to understand it deeply. The code lives in `labs/` | No |
| **Review** | Interview practice: a cumulative quiz plus a system-design exercise or a mock interview | No |

Every iteration, whatever its type, has the same parts: a quiz before, theory, the work, a quiz after and interview questions. See [iterations/README.md](iterations/README.md).

## Phases

| Phase | Iterations | Theme | What works at the end |
|---|---|---|---|
| 0 | 000–010 | [LLM inference](#phase-0-llm-inference) | Benchmarked model servers on the 8 GPUs, behind an OpenAI-compatible API |
| 1 | 011–019 | [LLM application basics](#phase-1-llm-application-basics) | A tested, traced agent loop with tools and structured output |
| 2 | 020–035 | [Data platform: batch](#phase-2-data-platform-batch) | Taxi data flows on a schedule from raw files to tested tables and metrics in a lakehouse |
| 3 | 036–045 | [Text-to-SQL agent](#phase-3-text-to-sql-agent) | The agent answers data questions with measured accuracy; evals gate every change |
| 4 | 046–058 | [Retrieval](#phase-4-retrieval) | Hybrid search with reranking finds the right tables, metrics, past queries and docs |
| 5 | 059–072 | [Agent engineering](#phase-5-agent-engineering) | A production-grade agent: MCP tools, durable state, sandbox, memory, guardrails, access control |
| 6 | 073–081 | [Streaming and operational data](#phase-6-streaming-and-operational-data) | Live events and the agent's own usage data reach the lakehouse in near real time |
| 7 | 082–093 | [Production](#phase-7-production) | API, UI, dashboards and CI/CD; the whole stack starts with one command and has known limits |
| 8 | 094–103 | [Fine-tuning](#phase-8-fine-tuning) | A small SQL model trained on these GPUs, evaluated and served behind the gateway |
| 9 | 104–111 | [Flywheel and capstone](#phase-9-flywheel-and-capstone) | The system improves from its own usage; final benchmark and write-up |

By type: 62 Build, 29 Lab, 10 Foundations, 11 Review.

---

## Phase 0: LLM inference

How a model runs on a GPU, and how to serve it well. Ends with model servers you have measured yourself.

### 000 · Setup and first LLM call
`Build` · Create a reproducible Python environment for the V100 GPUs, measure them, and get a first answer from a local model.
- **Key terms:** VRAM, fp16 and bf16, Tensor Cores, memory bandwidth, compute capability, lock file
- **Interview:** "How do you estimate the GPU memory needed to serve an LLM?"

### 001 · Tokens and generation
`Lab` · See how text becomes tokens and how the model picks each next token. Change temperature and top-p and watch the output change.
- **Key terms:** token, BPE, chat template, logits, softmax, temperature, top-p, greedy decoding
- **Interview:** "Explain temperature and top-p. What would you use for SQL generation?"

### 002 · Attention from scratch
`Foundations` · Write self-attention and one transformer block in about 80 lines of PyTorch, and check the shapes against the real model's configuration.
- **Key terms:** query, key and value, scaled dot-product attention, causal mask, multi-head attention, residual connection, layer norm, MLP block
- **Interview:** "Explain self-attention. Why do we divide by the square root of the dimension?"

### 003 · A tiny GPT
`Foundations` · Train a small character-level transformer on one GPU in a few minutes. Watch the loss fall and the samples improve.
- **Key terms:** next-token prediction, cross-entropy loss, embedding, positional encoding (RoPE), perplexity, overfitting
- **Interview:** "How is an LLM trained? What is perplexity?"

### 004 · KV cache by hand
`Foundations` · Write the generation loop twice, with and without a KV cache. Measure the speed-up and calculate the cache's memory.
- **Key terms:** KV cache, prefill and decode, quadratic vs linear cost, cache memory per token
- **Interview:** "What is the KV cache and why does it matter for serving?"

### 005 · Serve the model as an API
`Build` · Start an OpenAI-compatible server for the model. Call it with curl and the OpenAI SDK, and stream the tokens.
- **Key terms:** OpenAI-compatible API, chat completions, streaming with server-sent events, time to first token, health check
- **Interview:** "What happens between an HTTP request arriving and the first token going out?"

### 006 · Inference engines
`Lab` · Benchmark the candidate engines (vLLM, llama.cpp, plain Transformers) on the V100: tokens per second, time to first token, memory, and whether they support this GPU at all. Record the decision.
- **Key terms:** inference engine, PagedAttention, GGUF, throughput vs latency, hardware support matrix
- **Interview:** "How would you choose an inference engine for a new deployment?"

### 007 · Quantization
`Lab` · Run one model at fp16, 8-bit and 4-bit. Measure memory, speed and answer quality on a small test.
- **Key terms:** post-training quantization, calibration, AWQ, GPTQ, GGUF quantization levels, quality loss
- **Interview:** "What does quantization trade off? When would you serve a 4-bit model?"

### 008 · Batching and concurrency
`Lab` · Load the server with 1 to 64 parallel clients. Plot throughput against latency and find the point where it saturates.
- **Key terms:** continuous batching, queueing, p50, p95 and p99 latency, saturation, throughput–latency curve
- **Interview:** "Why does batching raise throughput? How do you size a service for p95 latency?"

### 009 · Model selection and multi-GPU
`Lab` · Run a larger model across four GPUs. Compare candidate models on a small SQL and reasoning test, then choose the main model, the small model and which GPU runs what.
- **Key terms:** tensor parallelism, NVLink, NUMA, public benchmark vs your own eval, model licence
- **Interview:** "How do you pick a model for a product?"

### 010 · Review: LLM serving
`Review` · Cumulative quiz on Phase 0, then a system-design exercise.
- **System design:** "Design an LLM serving platform for 1,000 users on a fixed set of GPUs."

---

## Phase 1: LLM application basics

The building blocks of every LLM application, each written by hand once.

### 011 · LLM client
`Build` · Write a typed, asynchronous client: settings from the environment, timeouts, retries with backoff, and streaming.
- **Key terms:** async and await, typed settings, exponential backoff with jitter, timeout budget, idempotent request
- **Interview:** "How do you call an LLM API reliably?"

### 012 · Prompt engineering
`Lab` · Try a system prompt, few-shot examples, and reasoning on and off. Measure each change on 20 fixed questions.
- **Key terms:** system prompt, zero-shot and few-shot, chain of thought, reasoning models, prompts as versioned code
- **Interview:** "How do you improve a prompt systematically instead of by feel?"

### 013 · Structured output
`Build` · Make the model return JSON that always matches a schema: constrained decoding, validation, and a repair step for bad output.
- **Key terms:** JSON schema, constrained (guided) decoding, grammar, Pydantic validation, retry with error feedback
- **Interview:** "How do you get reliable JSON from an LLM?"

### 014 · Function calling
`Build` · Describe a tool with a schema, parse the model's tool call, run it, and send the result back.
- **Key terms:** tool schema, tool call and tool result messages, parallel tool calls, tool choice
- **Interview:** "How does function calling work under the hood?"

### 015 · The agent loop
`Build` · Write the loop by hand, with no framework: the model picks a tool, the tool runs, the result goes back, until the task is done.
- **Key terms:** ReAct, agent vs workflow, stop condition, step limit, tool errors as observations
- **Interview:** "What is an agent? When would you not use one?"

### 016 · Testing LLM code
`Build` · Test the loop with a fake model and recorded responses. Add the first GitHub Actions workflow: lint, type check, tests.
- **Key terms:** unit test vs eval, test double, record and replay, determinism, continuous integration
- **Interview:** "How do you test code that calls an LLM?"

### 017 · Tracing
`Build` · Record a span for every model call and tool call with OpenTelemetry, and view whole runs in a self-hosted tracing UI.
- **Key terms:** trace, span, OpenTelemetry, GenAI semantic conventions, token usage, sampling
- **Interview:** "A user reports a bad answer from yesterday. How do you debug it?"

### 018 · LLM gateway
`Build` · Put a gateway in front of the model servers: one endpoint, model aliases, fallbacks, API keys, usage logs.
- **Key terms:** gateway, routing, fallback, rate limit, virtual key, budget
- **Interview:** "Why put a gateway between applications and models?"

### 019 · Review: agent basics
`Review` · Cumulative quiz on Phase 1, then mock interview questions on agents.
- **Exercise:** draw the agent loop from memory and explain every message that crosses it.

---

## Phase 2: Data platform: batch

A real lakehouse for the agent to query, built the way a data engineering team would build it. The data is the public NYC taxi trip records: billions of rows, with real quality problems.

### 020 · Get the data
`Build` · Download trip files and the zone lookup table into object storage, with a job that is safe to run twice.
- **Key terms:** ingestion, landing zone, object storage, idempotency, manifest, checksum
- **Interview:** "How do you make an ingestion job idempotent?"

### 021 · Parquet internals
`Foundations` · Open a Parquet file and look at its row groups, column statistics and encodings. Compare its size and scan speed with CSV.
- **Key terms:** columnar storage, row group, dictionary and run-length encoding, predicate pushdown, projection pushdown, compression
- **Interview:** "Why is Parquet faster than CSV for analytics?"

### 022 · DuckDB and analytical SQL
`Build` · Query the files directly, profile the data, and read a query plan.
- **Key terms:** OLAP vs OLTP, vectorized execution, EXPLAIN ANALYZE, aggregation, data profiling
- **Interview:** "What is the difference between OLTP and OLAP systems?"

### 023 · SQL kata: windows and CTEs
`Foundations` · Solve 10 interview-style queries on the taxi data.
- **Key terms:** window function, PARTITION BY, ROW_NUMBER, RANK and DENSE_RANK, LAG and LEAD, running total, CTE, top N per group, gaps and islands
- **Interview:** "Find the top 3 zones by revenue for each day." "Find each driver's longest streak of working days."

### 024 · Lakehouse tables with Iceberg
`Build` · Start object storage and a catalog, load the raw files into bronze Iceberg tables, and query an older version of a table.
- **Key terms:** lakehouse, table format, catalog, snapshot, time travel, schema evolution, ACID on object storage
- **Interview:** "What problem does Iceberg solve that a folder of Parquet files does not?"

### 025 · Iceberg internals
`Foundations` · Open the metadata files and follow a query from the catalog to the data files. Run a compaction and change a partition scheme.
- **Key terms:** metadata file, manifest list, manifest, hidden partitioning, partition evolution, small-files problem, compaction, copy-on-write vs merge-on-read
- **Interview:** "How does Iceberg make a commit atomic?"

### 026 · dbt: the silver layer
`Build` · Start a dbt project. Staging models clean, type and deduplicate the bronze data.
- **Key terms:** ELT, dbt model, source and ref, materialization, medallion architecture (bronze, silver, gold), deduplication
- **Interview:** "ETL or ELT? What does dbt actually do?"

### 027 · Dimensional modeling: the gold layer
`Build` · Build a star schema: a trips fact table with zone, date and vendor dimensions, and history tracking on a dimension that changes.
- **Key terms:** fact, dimension, grain, star vs snowflake schema, surrogate key, slowly changing dimension types 1 and 2
- **Interview:** "Design a star schema for ride data. What is the grain of your fact table?"

### 028 · Data quality and contracts
`Build` · Add tests (unique, not null, ranges, relationships), model contracts and freshness checks. Send bad rows to quarantine.
- **Key terms:** data quality dimensions, data contract, freshness, quarantine, fail fast vs warn
- **Interview:** "How do you stop bad data from reaching a dashboard?"

### 029 · Orchestration with Dagster
`Build` · Run the pipeline as scheduled assets with monthly partitions and retries, with dbt inside it.
- **Key terms:** DAG, asset-based vs task-based orchestration, partition, schedule, sensor, retry
- **Interview:** "What does an orchestrator do that cron does not?"

### 030 · Incremental loads and backfills
`Build` · Process only new months, merge changes, handle rows that arrive late, and re-run an old month without creating duplicates.
- **Key terms:** incremental model, MERGE (upsert), backfill, late-arriving data, watermark, idempotent re-run
- **Interview:** "How do you backfill a year of data without duplicates?"

### 031 · Query performance
`Lab` · Measure what partitioning, sort order and file size do to real queries.
- **Key terms:** partition pruning, clustering, data skipping, hash join and sort-merge join, cardinality, table statistics
- **Interview:** "A query is slow. How do you investigate?"

### 032 · Distributed engines: Spark
`Lab` · Run the same transformation with Spark on the Iceberg tables. Read the Spark UI, then create a skewed join and fix it.
- **Key terms:** driver and executor, partition, shuffle, narrow vs wide transformation, broadcast join, data skew, lazy evaluation
- **Interview:** "What is a shuffle? How do you handle data skew?"

### 033 · Semantic layer
`Build` · Define metrics and dimensions once (revenue, trips, average tip) and query them by name.
- **Key terms:** semantic layer, metric, measure, dimension, single source of truth
- **Interview:** "Why is a semantic layer valuable, especially for an LLM?"

### 034 · Data docs and lineage
`Build` · Describe every table and column, generate the documentation, and follow lineage from a raw file to a metric. These descriptions later feed the agent.
- **Key terms:** data catalog, table-level and column-level lineage, OpenLineage, metadata
- **Interview:** "A number on a dashboard is wrong. How do you trace it back?"

### 035 · Review: batch data platform
`Review` · Cumulative quiz on Phase 2, then a system-design exercise.
- **System design:** "Design the analytics platform for a ride-hailing company."

---

## Phase 3: Text-to-SQL agent

The first version of the real product, and the measurement system that every later change depends on.

### 036 · A safe SQL tool
`Build` · Give the agent a SQL tool with a read-only database role. Parse every query and reject anything that is not a SELECT, add a row limit and a timeout, and truncate large results.
- **Key terms:** least privilege, SQL syntax tree, allow-list, statement timeout, result truncation
- **Interview:** "How do you let an LLM run SQL safely?"

### 037 · Schema as context
`Build` · Add tools that list tables and describe columns, and pick the tables relevant to a question.
- **Key terms:** schema linking, context budget, column descriptions, sample values
- **Interview:** "The warehouse has 500 tables. What goes into the prompt?"

### 038 · Text-to-SQL agent v1
`Build` · Connect it end to end: question, SQL, result, answer. When a query fails, the error goes back to the model to fix.
- **Key terms:** text-to-SQL, self-correction loop, execution feedback, SQL dialect, ambiguous question
- **Interview:** "Walk me through a text-to-SQL system. Where does it fail?"

### 039 · Golden dataset
`Build` · Write 50 questions with verified SQL and answers, across difficulty levels.
- **Key terms:** golden set, ground truth, coverage, difficulty tiers, held-out set, contamination
- **Interview:** "How do you build an evaluation set from nothing?"

### 040 · Eval harness
`Build` · Run the agent over the golden set, score it by comparing query results, and record the first baseline number.
- **Key terms:** execution accuracy, exact match vs result match, baseline, run-to-run variance, confidence interval
- **Interview:** "How do you evaluate a text-to-SQL system?"

### 041 · LLM as judge
`Build` · Grade free-text answers with a rubric and a judge model. Check the judge against your own labels.
- **Key terms:** LLM judge, rubric, pointwise vs pairwise grading, judge bias, agreement (Cohen's kappa), calibration
- **Interview:** "When can you trust an LLM judge?"

### 042 · Error analysis
`Lab` · Read every failure, group them into categories, fix the biggest category, and measure again.
- **Key terms:** error analysis, failure taxonomy, Pareto principle, regression
- **Interview:** "Accuracy is 60%. What do you do next?"

### 043 · Prompt iteration with experiment tracking
`Lab` · Try prompt and few-shot variants, log every run, and keep the winner.
- **Key terms:** experiment tracking, ablation, prompt versioning, overfitting to the eval set, dev and test split
- **Interview:** "How do you know a prompt change really helped?"

### 044 · Evals in CI
`Build` · Run a small eval on every pull request and fail it when accuracy drops below a threshold.
- **Key terms:** regression gate, smoke eval vs full eval, flaky eval, threshold, cost of evaluation
- **Interview:** "How do evals fit into CI/CD?"

### 045 · Review: evaluation
`Review` · Cumulative quiz on Phase 3, then a mock interview.
- **Mock question:** "How would you evaluate an LLM feature from first prototype to production?"

---

## Phase 4: Retrieval

Finding the right context: which tables, which metric definitions, which past queries, which documents. Every technique is measured before it is kept.

### 046 · Embeddings
`Foundations` · Embed sentences on a GPU, compute cosine similarity by hand, and plot which sentences land close together.
- **Key terms:** embedding, cosine similarity, dot product, dimension, bi-encoder, pooling
- **Interview:** "What is an embedding? How are embedding models trained?"

### 047 · Vector search internals
`Foundations` · Compare exact search with an HNSW index on a million vectors: recall, speed and memory.
- **Key terms:** exact vs approximate nearest neighbours, HNSW, IVF, product quantization, recall@k, index parameters
- **Interview:** "How does HNSW work, and what do you trade for speed?"

### 048 · Document ingestion and chunking
`Build` · Parse the data dictionary PDFs, the dbt docs and the metric definitions, and split them into chunks with metadata.
- **Key terms:** parsing, chunking (fixed, recursive, by structure), overlap, metadata, idempotent re-indexing
- **Interview:** "How do you chunk documents? What goes wrong?"

### 049 · Vector store
`Build` · Create a collection in a vector database, load the chunks, and run the first semantic search with metadata filters.
- **Key terms:** vector database, collection, payload filter, upsert, distance metric
- **Interview:** "pgvector or a dedicated vector database?"

### 050 · Retrieval evals
`Build` · Label which chunks answer which questions, then measure retrieval on its own.
- **Key terms:** recall@k, precision@k, MRR, nDCG, relevance labels, retrieval errors vs generation errors
- **Interview:** "RAG answers are bad. Is it retrieval or generation? How do you tell?"

### 051 · Hybrid search
`Lab` · Add keyword search (BM25), fuse it with vector search, and measure the difference.
- **Key terms:** BM25, sparse vs dense retrieval, vocabulary mismatch, reciprocal rank fusion
- **Interview:** "Why combine keyword and vector search?"

### 052 · Reranking
`Lab` · Rerank the top 50 results with a cross-encoder on a GPU. Weigh the quality gain against the added latency.
- **Key terms:** cross-encoder vs bi-encoder, two-stage retrieval, rerank depth, latency budget
- **Interview:** "What does a reranker add, and what does it cost?"

### 053 · Chunking and contextual retrieval
`Lab` · Vary chunk size and overlap, and add document context to each chunk. Measure each variant.
- **Key terms:** chunk-size trade-off, contextual chunk, parent-document retrieval, late chunking
- **Interview:** "How do you pick a chunk size?"

### 054 · RAG tool with citations
`Build` · Give the agent a document search tool. Answers cite their sources, and the agent says so when it finds nothing.
- **Key terms:** grounding, citation, faithfulness, abstention, context precision
- **Interview:** "How do you reduce hallucination in a RAG system?"

### 055 · Retrieval for SQL
`Build` · Retrieve the relevant tables, metric definitions and similar verified queries as examples, then re-run the SQL evals.
- **Key terms:** dynamic few-shot, verified-query library, schema retrieval, example selection
- **Interview:** "How do you scale text-to-SQL to a large warehouse?"

### 056 · Query rewriting and agentic retrieval
`Lab` · Try rewriting the query, generating several queries and splitting a question into parts. Then let the agent decide when and what to search, and compare.
- **Key terms:** query rewriting, HyDE, multi-hop question, agentic RAG, retrieval as a tool
- **Interview:** "Classic RAG or agentic RAG? What changes?"

### 057 · RAG vs long context
`Lab` · Put the whole schema and all the docs in the prompt, and compare with retrieval on accuracy, latency and tokens.
- **Key terms:** long context, lost in the middle, context rot, prefix caching, cost per query
- **Interview:** "Context windows are huge now. Is RAG still needed?"

### 058 · Review: RAG
`Review` · Cumulative quiz on Phase 4, then a system-design exercise.
- **System design:** "Design RAG over 10 million documents."

---

## Phase 5: Agent engineering

From a working loop to an agent you could put in front of a company: reliable, secure, and checked.

### 059 · Tools as MCP servers
`Build` · Move the warehouse and document tools into Model Context Protocol servers. The agent becomes an MCP client.
- **Key terms:** Model Context Protocol, server and client, tools, resources and prompts, transport, tool discovery
- **Interview:** "What is MCP and what problem does it solve?"

### 060 · Agent as a state machine
`Build` · Make the steps explicit (understand, plan, act, verify, answer) with typed state, a checkpoint after each step, and the ability to resume.
- **Key terms:** state machine, typed state, checkpoint, durable execution, workflow vs agent
- **Interview:** "How do you make a long-running agent reliable?"

### 061 · Code-execution sandbox
`Build` · Add a tool that runs model-written Python in a locked-down container, to analyse results and draw charts.
- **Key terms:** sandbox, container isolation, no network access, resource limits, code-interpreter pattern
- **Interview:** "How do you safely run code that an LLM wrote?"

### 062 · Context engineering
`Build` · Give each part of the prompt a token budget, truncate large tool results, compact old turns, and keep the start of the prompt stable so the cache is reused.
- **Key terms:** context engineering, token budget, compaction, tool-result truncation, prefix caching, context rot
- **Interview:** "After 20 steps the context is full. What do you do?"

### 063 · Memory
`Build` · Store conversations in Postgres. Add long-term memory of user preferences and learned facts, retrieved when relevant.
- **Key terms:** short-term vs long-term memory, episodic and semantic memory, what to write and when, stale memory
- **Interview:** "How would you give an agent memory?"

### 064 · Verification
`Build` · Add a verifier step: does the SQL answer the question asked, and does every number in the answer come from a query result?
- **Key terms:** self-critique, verifier, groundedness check, reflection, cost of verification
- **Interview:** "How do you catch an answer that is wrong but sounds right?"

### 065 · Guardrails
`Build` · Check inputs and outputs with a small model and with fixed rules. Treat everything a tool returns as untrusted data.
- **Key terms:** guardrail, direct and indirect prompt injection, PII, rule-based vs model-based checks, defence in depth
- **Interview:** "What is indirect prompt injection, and how do you defend against it?"

### 066 · Access control
`Build` · Give each user a database role. The database enforces row and column permissions, and the agent runs queries as that user.
- **Key terms:** authentication vs authorization, role-based access control, row-level security, column masking, confused deputy
- **Interview:** "How do you stop the agent from showing a user data they must not see?"

### 067 · Human in the loop
`Build` · The agent asks a clarifying question when the request is ambiguous, and asks for approval before an expensive query.
- **Key terms:** human in the loop, interrupt and resume, clarification, approval gate, cost estimate
- **Interview:** "When should an agent ask instead of act?"

### 068 · Multi-agent
`Lab` · Build an orchestrator with a SQL-writer and an analyst sub-agent. Compare it with the single agent on quality, cost and latency.
- **Key terms:** orchestrator and workers, sub-agent, context isolation, handoff, coordination cost
- **Interview:** "When is a multi-agent system worth the complexity?"

### 069 · Frameworks
`Lab` · Rebuild the loop in two agent frameworks. Compare the code, the control you keep and how easy it is to debug, then record a build-or-adopt decision.
- **Key terms:** framework trade-offs, leaky abstraction, lock-in
- **Interview:** "Would you use an agent framework? Why, or why not?"

### 070 · Trajectory evals
`Build` · Evaluate the path, not only the answer: tool choice, number of steps, wasted calls, cost.
- **Key terms:** trajectory, tool-call accuracy, step efficiency, end-to-end vs component evals
- **Interview:** "How do you evaluate an agent, and not just its final answer?"

### 071 · Red teaming
`Lab` · Attack your own agent: instructions hidden in data, attempts to extract data, jailbreaks, runaway queries. Fix what breaks and keep the attacks as tests.
- **Key terms:** red teaming, threat model, data exfiltration, OWASP Top 10 for LLM applications, security regression suite
- **Interview:** "What are the main security risks of an LLM agent?"

### 072 · Review: agent design
`Review` · Cumulative quiz on Phase 5, then a system-design exercise.
- **System design:** "Design a text-to-SQL agent for 1,000 analysts."

---

## Phase 6: Streaming and operational data

The other half of data engineering: events, operational databases and near-real-time data.

### 073 · Kafka basics with Redpanda
`Build` · Start a broker, produce simulated live trip events, and read them with a consumer group.
- **Key terms:** topic, partition, offset, consumer group, replication, retention, ordering guarantee
- **Interview:** "How does Kafka guarantee ordering? What is a consumer group?"

### 074 · Streaming ingestion
`Build` · Write a consumer that lands events in the bronze layer in small batches and survives restarts without losing or duplicating data.
- **Key terms:** at-least-once, at-most-once and exactly-once delivery, offset commit, idempotent sink, deduplication key, micro-batch
- **Interview:** "How do you get exactly-once processing?"

### 075 · Stream processing
`Lab` · Compute trips per zone per minute with a stream processor. Add windows and handle events that arrive late.
- **Key terms:** event time vs processing time, tumbling, sliding and session windows, watermark, late data, state
- **Interview:** "Event time or processing time? What is a watermark?"

### 076 · Application database
`Build` · Design the Postgres schema for users, conversations, messages and feedback, with migrations and indexes.
- **Key terms:** normalization, primary and foreign keys, B-tree index, transaction, ACID, isolation levels, migration
- **Interview:** "Explain the isolation levels. When do you add an index?"

### 077 · Change data capture
`Build` · Stream every change in Postgres to the broker and on into the lakehouse. The agent's own usage becomes analytics data.
- **Key terms:** change data capture, write-ahead log, logical replication, outbox pattern, initial snapshot, tombstone
- **Interview:** "How do you replicate an operational database into a warehouse?"

### 078 · Schemas in streams
`Lab` · Add a schema registry, change an event's schema, and see which consumers break.
- **Key terms:** schema registry, Avro and Protobuf, backward and forward compatibility, schema evolution
- **Interview:** "How do you change an event schema without breaking consumers?"

### 079 · Batch plus stream
`Build` · Serve one view over historical batch tables and fresh stream data, so the agent can answer "what happened in the last 10 minutes?"
- **Key terms:** Lambda vs Kappa architecture, freshness vs cost, serving layer, reconciling late data
- **Interview:** "Lambda or Kappa architecture?"

### 080 · Airflow
`Lab` · Rebuild the batch pipeline as an Airflow DAG and compare it with the Dagster version.
- **Key terms:** DAG, operator, task, XCom, executor, scheduler, catchup
- **Interview:** "Explain Airflow's architecture."

### 081 · Review: streaming
`Review` · Cumulative quiz on Phase 6, then a system-design exercise.
- **System design:** "Design a real-time pipeline for ride events."

---

## Phase 7: Production

Everything a system needs before real users touch it.

### 082 · API service
`Build` · Build the API: an endpoint that streams tokens and agent events, with request validation.
- **Key terms:** REST, asynchronous I/O, server-sent events vs WebSocket, backpressure, request ID
- **Interview:** "How do you stream LLM output to a browser?"

### 083 · Auth, rate limits and tenants
`Build` · Add API keys and signed tokens, with a rate limit and a token budget per user.
- **Key terms:** JWT, API key, token-bucket rate limiting, quota, multi-tenancy, noisy neighbour
- **Interview:** "Design rate limiting for an LLM API."

### 084 · Chat UI
`Build` · Build the chat front end: streamed answer, the SQL, a table, a chart, sources, and feedback buttons.
- **Key terms:** streaming UX, transparency (show the SQL), feedback capture
- **Interview:** "What should a user see while an agent is working?"

### 085 · Docker and Compose
`Build` · Build container images for each service. One Compose file starts the whole stack with health checks.
- **Key terms:** image vs container, layer, multi-stage build, volume, network, health check
- **Interview:** "How do you containerize a GPU service?"

### 086 · Metrics and dashboards
`Build` · Collect metrics and build dashboards: request rate, errors, latency, time to first token, tokens per second, queue length, GPU use and temperature.
- **Key terms:** metrics vs logs vs traces, RED and USE methods, histogram, percentile, alert
- **Interview:** "What do you monitor for an LLM service?"

### 087 · Caching
`Lab` · Measure three caches: the model's prefix cache, an exact result cache and a semantic cache. Record hit rates, savings, and how often a cached answer is wrong.
- **Key terms:** prefix caching, semantic cache, time to live, invalidation, stale answer
- **Interview:** "What can you cache in an LLM application, and what are the risks?"

### 088 · Load testing and capacity
`Lab` · Simulate many users against the full stack. Find the bottleneck and work out how many users one GPU can serve.
- **Key terms:** load test, bottleneck, SLI, SLO and error budget, capacity planning
- **Interview:** "How many GPUs do you need for 10,000 daily users?"

### 089 · Latency optimization
`Lab` · Run tool calls in parallel, send easy steps to the small model, try speculative decoding and trim prompts. Measure before and after for each step.
- **Key terms:** latency budget, model routing, parallel tool calls, speculative decoding, perceived latency
- **Interview:** "The agent takes 30 seconds to answer. How do you speed it up?"

### 090 · Reliability
`Build` · Add timeouts, retries, a circuit breaker and a fallback model. Test it by stopping a model server during a request.
- **Key terms:** circuit breaker, fallback, graceful degradation, idempotent retry, chaos test
- **Interview:** "What happens to your product when the model server goes down?"

### 091 · CI/CD
`Build` · Complete the pipeline: lint, type check, tests, eval gate and image build on every pull request, with pre-commit hooks and release tags.
- **Key terms:** continuous integration vs delivery, pipeline stage, build artifact, semantic versioning, rollback
- **Interview:** "Describe a CI/CD pipeline for an ML or LLM service."

### 092 · Kubernetes
`Lab` · Start a single-node cluster with the NVIDIA GPU operator and deploy the model server on it.
- **Key terms:** pod, deployment, service, GPU resource request, readiness and liveness probes, autoscaling
- **Interview:** "How do you run GPU workloads on Kubernetes?"

### 093 · Review: production
`Review` · Cumulative quiz on Phase 7, then a system-design exercise.
- **System design:** "Take an LLM product to 10,000 users: capacity, cost and reliability."

---

## Phase 8: Fine-tuning

Training on your own GPUs, with data your own system produced, and an honest comparison at the end.

### 094 · Training loop by hand
`Foundations` · Fine-tune a small model for a few steps with a loop you write yourself.
- **Key terms:** forward and backward pass, AdamW, learning-rate schedule and warm-up, mixed precision, gradient accumulation, gradient clipping
- **Interview:** "Walk me through one training step. Why use mixed precision?"

### 095 · Training data
`Build` · Build a text-to-SQL training set from the golden data plus questions written by the large model. Keep only examples whose SQL runs and gives the right result. Split it with no leakage.
- **Key terms:** synthetic data, verification by execution, data leakage, deduplication, train, validation and test split
- **Interview:** "How do you build a fine-tuning dataset?"

### 096 · LoRA from scratch
`Foundations` · Implement a LoRA layer by hand and count the parameters it trains.
- **Key terms:** low-rank adaptation, rank, alpha, target modules, merging an adapter
- **Interview:** "How does LoRA work? Why is a low rank enough?"

### 097 · Fine-tune a small model
`Build` · Fine-tune a small model for text-to-SQL with LoRA on one V100 in fp16.
- **Key terms:** instruction tuning, chat-format training data, loss masking, epoch, early stopping, signs of overfitting
- **Interview:** "Training loss goes down but eval accuracy gets worse. Why?"

### 098 · Multi-GPU training
`Lab` · Run the same training on 1, 2 and 4 GPUs and measure how well it scales.
- **Key terms:** data parallelism, DDP, gradient synchronization, effective batch size, FSDP
- **Interview:** "How does distributed training work? Why are 4 GPUs not 4 times faster?"

### 099 · Evaluate and serve the adapter
`Build` · Compare the base model, the fine-tuned model and the large model on the SQL evals: accuracy, latency, cost. Serve the adapter, and route SQL writing to it if it wins.
- **Key terms:** adapter serving, model routing, quality–cost frontier, catastrophic forgetting
- **Interview:** "Fine-tune, RAG or a better prompt? How do you decide?"

### 100 · Distillation
`Lab` · Let the large model label more data, train the small one on it, and plot quality against model size.
- **Key terms:** knowledge distillation, teacher and student, pseudo-labelling
- **Interview:** "How would you get large-model quality at small-model cost?"

### 101 · Embedding fine-tuning
`Lab` · Train the embedding model on our own question–document pairs with hard negatives. Measure recall before and after.
- **Key terms:** contrastive loss, in-batch negatives, hard-negative mining
- **Interview:** "How would you improve retrieval for a specialised domain?"

### 102 · Experiment tracking and model registry
`Build` · Track runs, parameters, metrics and artifacts. Register model versions and promote one to production.
- **Key terms:** experiment tracking, model registry, lineage, reproducibility, promotion and rollback
- **Interview:** "How do you manage model versions?"

### 103 · Review: training
`Review` · Cumulative quiz on Phase 8, then a mock interview.
- **Mock question:** "You have 4 GPUs and a week. Would you fine-tune? Talk me through the decision."

---

## Phase 9: Flywheel and capstone

Closing the loop, so the system gets better from being used, and finishing the project properly.

### 104 · Feedback loop
`Build` · Send thumbs and corrected SQL from the UI to Postgres, through change data capture into the lakehouse, and out as new eval cases and training examples.
- **Key terms:** data flywheel, explicit vs implicit feedback, labelling queue, human review
- **Interview:** "How does your system get better over time?"

### 105 · Online evaluation and A/B tests
`Build` · Send a share of traffic to a new prompt and compare the two with a significance test.
- **Key terms:** A/B test, canary release, shadow mode, statistical significance, sample size, guardrail metric
- **Interview:** "How do you roll out a model or prompt change safely?"

### 106 · Drift and monitoring
`Build` · Detect drift in the incoming data. Run the judge on a sample of production traces, and alert when quality drops.
- **Key terms:** data drift, concept drift, online judge, sampling, alert fatigue
- **Interview:** "How do you know quality has dropped in production?"

### 107 · Cost model
`Lab` · Work out the cost per question on your own GPUs and through an API, and find the break-even point.
- **Key terms:** cost per token, GPU-hour, utilisation, total cost of ownership, build vs buy
- **Interview:** "Self-host or call an API?"

### 108 · Governance and privacy
`Build` · Tag and mask personal data in the pipeline, set retention rules, delete one user's data everywhere including the lakehouse, and keep an audit log.
- **Key terms:** PII, data classification, retention, right to erasure, row-level delete, audit trail
- **Interview:** "How do you delete one user's data from a data lake?"

### 109 · Final benchmark and write-up
`Build` · Run the full eval suite on the finished system. Publish the results, the architecture and the lessons learned, and polish the README.
- **Key terms:** benchmark report, ablation summary, technical writing
- **Interview:** "Tell me about a project you are proud of." This repo is the answer.

### 110 · Mock interview: AI engineering
`Review` · A full mock loop: fundamentals, a system design, and a deep dive into this project.

### 111 · Mock interview: data engineering
`Review` · A full mock loop: SQL, data modeling, a pipeline design, and a deep dive into this project.

---

## Interview topics and where they are covered

| Topic | Iterations |
|---|---|
| Transformers, attention, training basics | 002, 003, 004, 094 |
| Tokenization and sampling | 001 |
| Inference, quantization, serving, GPUs | 000, 004–010, 087–089 |
| Prompting and structured output | 012, 013, 043 |
| Tools, agents, MCP | 014, 015, 059–069 |
| RAG and search | 046–058, 101 |
| Evaluation | 039–045, 050, 070, 105, 106 |
| Security and guardrails | 036, 065, 066, 071 |
| Fine-tuning and distributed training | 094–103 |
| LLM operations: tracing, gateway, cost, reliability | 017, 018, 086, 090, 107 |
| SQL | 022, 023, 031 |
| Data modeling | 027, 033, 076 |
| File and table formats, lakehouse | 021, 024, 025 |
| Pipelines: ingestion, dbt, quality, orchestration | 020, 026, 028–030, 034, 080 |
| Distributed processing: Spark | 032 |
| Streaming, Kafka, CDC | 073–079 |
| Databases and transactions | 076, 077 |
| Governance and privacy | 066, 108 |
| DevOps: Docker, CI/CD, Kubernetes, monitoring | 016, 085, 086, 091, 092 |
| System design | 010, 035, 058, 072, 081, 093 |
