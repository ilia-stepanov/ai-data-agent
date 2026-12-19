# Interview questions: Iteration 000

After this iteration you can answer these. Pick two, say your answer out loud in under 2 minutes, then compare with the model answers at the end.

## AI engineering

### 1. How do you estimate how much GPU memory you need to serve an LLM?

### 2. What is the difference between fp32, fp16, bf16 and int8? When would you use each?

### 3. Why is LLM inference usually memory-bound rather than compute-bound?

### 4. What is a token, and why does tokenization matter in practice?

## Data engineering and general

### 5. How do you make a Python project reproducible?

### 6. What is the difference between a data warehouse and a data lake?

---

## Model answers

Read these only after you have answered out loud.

### 1. How do you estimate how much GPU memory you need to serve an LLM?

Start with the weights: parameters × bytes per parameter. A 70B model in fp16 needs 140 GB; in int4 about 35 GB.

Then add the **KV cache**: for every token in every active request, each layer stores a key and a value vector. It grows with context length × number of concurrent requests, and for long contexts it can be bigger than the weights.

Add 10–20% for activations and framework overhead. Then pick GPUs: for example, a 70B fp16 model needs at least 2× 80 GB GPUs, or 8× 32 GB V100s with tensor parallelism.

### 2. What is the difference between fp32, fp16, bf16 and int8? When would you use each?

- **fp32:** 4 bytes, full precision. The safe default for training, but slow and large.
- **fp16:** 2 bytes, small range. Fast on Tensor Cores; in training it needs loss scaling to avoid overflow.
- **bf16:** 2 bytes, same range as fp32 with less precision. The standard for training and inference on Ampere and newer GPUs.
- **int8 / int4:** quantized. 2–4× smaller than fp16, used for inference to fit bigger models or run faster, with a small loss in quality.

On older GPUs like the V100 you use fp16, because there is no bf16 hardware.

### 3. Why is LLM inference usually memory-bound rather than compute-bound?

Generation has two phases. **Prefill** processes the whole prompt in parallel: lots of math per weight, so it is compute-bound. **Decode** makes one token at a time, and for each token the GPU reads every weight but does only a little math with it. So decode speed ≈ memory bandwidth ÷ model size.

The fixes all raise the math done per byte read: **batching** many requests together, **quantization** (fewer bytes to read), and **speculative decoding** (check several tokens per read).

### 4. What is a token, and why does tokenization matter in practice?

A token is a unit from the model's fixed vocabulary, usually a word or part of a word, built with an algorithm such as BPE. It matters because:

- **Cost and limits** are counted in tokens: context windows, API prices, speed.
- **Languages differ:** non-English text and code often need more tokens per word.
- **Quirks:** models struggle with tasks like counting letters, because they see tokens, not characters.

### 5. How do you make a Python project reproducible?

Declare dependencies in `pyproject.toml` and commit a **lock file** with exact versions (uv, Poetry or pip-tools). Pin the Python version. For system-level things like CUDA, use a container image. Keep data and models out of git, but make them easy to fetch with a script. Then a new machine reaches the same state with one command, like `uv sync`.

### 6. What is the difference between a data warehouse and a data lake?

A **data warehouse** stores cleaned, structured data in a fixed schema, designed for fast SQL analytics (Snowflake, BigQuery, Redshift). The schema is applied when data is written: *schema-on-write*.

A **data lake** stores raw data of any kind (files like Parquet, JSON, images) cheaply in object storage such as S3. The schema is applied when data is read: *schema-on-read*.

A **lakehouse** (Delta Lake, Apache Iceberg) adds warehouse features, such as transactions and schema enforcement, on top of lake storage. This is where the industry is heading.

*This is the question we asked the LLM in this iteration. Compare its answer with this one.*
