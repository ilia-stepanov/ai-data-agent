# Interview questions: Iteration 000

After this iteration you can answer these. Pick two, say your answer out loud in under 2 minutes, then compare with the model answers at the end.

The model answers use the real technical words, because an interviewer expects them. Each word is explained in plain English the first time it appears, so you know what you are saying. In the interview you say the technical word; the explanation is for you.

**Words used in the questions:**

- **LLM** (large language model): a program that has learned, from a huge amount of text, to guess the next piece of text. ChatGPT, Claude and Qwen3-8B (the model we run) are LLMs.
- **GPU** (graphics processing unit, or graphics card): a chip with thousands of simple calculators that all work at the same time. LLMs run on GPUs because they are mostly huge amounts of multiplication. Our server has 8 GPUs called NVIDIA V100, each with 32 GB of its own memory.

## AI engineering

### 1. How do you estimate how much GPU memory you need to serve an LLM?

(To **serve** a model means to run it so that people or programs can send it questions and get answers.)

### 2. What is the difference between fp32, fp16, bf16 and int8? When would you use each?

(These are four ways a computer can store a number. They differ in how many bytes each number takes and how exact it is.)

### 3. Why is LLM inference usually memory-bound rather than compute-bound?

(**Inference** = using a finished model to get answers. **Memory-bound** = slowed down mostly by reading data from memory. **Compute-bound** = slowed down mostly by doing the calculations.)

### 4. What is a token, and why does tokenization matter in practice?

(**Tokenization** = cutting text into the small pieces the model reads.)

## Data engineering and general

### 5. How do you make a Python project reproducible?

(**Reproducible** = anyone can rebuild exactly the same setup on another computer and get the same result.)

### 6. What is the difference between a data warehouse and a data lake?

(Both are places where a company keeps large amounts of data for analysis. The answer explains how they differ.)

---

## Model answers

Read these only after you have answered out loud.

### 1. How do you estimate how much GPU memory you need to serve an LLM?

Start with the weights: parameters × bytes per parameter. A 70B model in fp16 needs 140 GB; in int4 about 35 GB.

*Plain explanation:*

- **Parameters** (also called **weights**) are the numbers the model learned during training. "70B" means 70 billion of them. All of them must sit in GPU memory while the model runs.
- **Bytes per parameter** depends on the number format. **fp16** uses 2 bytes per number. **int4** uses half a byte (4 bits; a **bit** is a single 0 or 1, and 8 bits make one byte).
- How to read the formula: memory = how many numbers × how big each number is. 70 billion × 2 bytes = 140 billion bytes = 140 GB. 70 billion × 0.5 bytes = 35 GB.
- Our own example: Qwen3-8B has 8.2 billion parameters. 8.2 billion × 2 bytes = 16.4 GB, which PyTorch showed as 15.3 GiB (a **GiB** is a slightly bigger unit than a GB: 1,073,741,824 bytes instead of 1,000,000,000).

Then add the **KV cache**: for every token in every active request, each layer stores a key and a value vector. It grows with context length × number of concurrent requests, and for long contexts it can be bigger than the weights.

*Plain explanation:*

- A **token** is a small piece of text, often part of a word, that the model reads and writes as one unit.
- A model is a stack of processing steps called **layers** (Qwen3-8B has 36). For each token it reads, every layer computes two lists of numbers, called the **key** and the **value**. A list of numbers like this is called a **vector**.
- The **KV cache** (K = key, V = value) stores these lists so the model does not have to recompute them for every new token. Like taking notes while reading a book, so you do not reread from page 1 each time you turn a page.
- **Context length** = how many tokens one conversation has so far. **Concurrent requests** = how many conversations the server handles at the same moment. The cache grows with both, multiplied: twice as long conversations and twice as many of them means four times the cache.
- With very long conversations and many users, these notes can take more memory than the model itself.

Add 10–20% for activations and framework overhead. Then pick GPUs: for example, a 70B fp16 model needs at least 2× 80 GB GPUs, or 8× 32 GB V100s with tensor parallelism.

*Plain explanation:*

- **Activations** are the in-between results the model computes while working, like scrap paper during a maths test. **Framework overhead** is memory that the software itself (for example **PyTorch**, the main Python package for AI maths) uses for its own bookkeeping.
- Example: 140 GB of weights + 15% ≈ 161 GB, before the KV cache.
- One 80 GB GPU is too small for 140 GB, so you need at least two (160 GB). With our 32 GB V100s, 140 GB needs at least 5; in practice you use 8 to leave room for the KV cache and because splitting works best in powers of 2.
- **Tensor parallelism** is how you split one model across several GPUs: each layer's tables of numbers are cut into pieces, one piece per GPU, and the GPUs swap results after every layer. Like eight people each solving one part of the same big sum, then adding their parts together.

### 2. What is the difference between fp32, fp16, bf16 and int8? When would you use each?

First, the words. "fp" means **floating point**: the computer's way of storing a number with a decimal point, like scientific notation (1.25 × 2³). It has an **exponent** (the power, which sets how big or small a number can be: the **range**) and a **mantissa** (the digits, which set how exact it is: the **precision**). "int" means **integer**, a whole number. The number after the letters is how many bits each number uses.

- **fp32:** 4 bytes, full precision. The safe default for training, but slow and large.
  - *Plain:* about 7 exact digits and can hold enormous numbers (up to about 3 × 10³⁸). **Training** is how a model learns its weights. fp32 is safe but each number takes 4 bytes, and the GPU calculates with it slowly: on our V100 we measured 13.5 TFLOPS (**TFLOPS** = trillions of calculations per second).
- **fp16:** 2 bytes, small range. Fast on Tensor Cores; in training it needs loss scaling to avoid underflow (tiny numbers rounding to zero).
  - *Plain:* half the memory of fp32, about 3 exact digits, and the biggest number it can hold is 65,504. **Tensor Cores** are special circuits in the GPU that only do matrix multiplication (multiplying big tables of numbers) in small formats like fp16, very fast: on our V100 fp16 reached 93.1 TFLOPS, about 7× faster than fp32.
  - **Overflow** means a number gets bigger than the format can hold and turns into "infinity", which breaks the calculation. Like a car's odometer that cannot go past 99,999.
  - **Loss scaling** is the fix used in training. The **loss** is the number that says how wrong the model is; training uses it to compute tiny corrections. In fp16 those tiny numbers can be too small to store and turn into zero. So you multiply the loss by a big factor (for example 1,024) to keep the numbers in range, then divide the corrections by the same factor afterwards. The factor is lowered automatically if anything overflows.
- **bf16:** 2 bytes, same range as fp32 with less precision. The standard for training and inference on Ampere and newer GPUs.
  - *Plain:* "bf" = brain float, invented at Google Brain. It keeps fp32's exponent, so it can hold numbers just as big as fp32 and does not overflow, but it keeps only about 2 exact digits. **Inference** = using a finished model to get answers. **Ampere** is NVIDIA's GPU generation from 2020 (for example the A100); it was the first to have bf16 circuits.
- **int8 / int4:** quantized. 2–4× smaller than fp16, used for inference to fit bigger models or run faster, with a small loss in quality.
  - *Plain:* **quantization** means storing weights as small whole numbers (int8 = 1 byte, range −128 to 127; int4 = half a byte, range −8 to 7) plus a **scale factor**, one number that converts them back to roughly the original values. Example: Qwen3-8B is 16 GB in fp16, 8 GB in int8, 4 GB in int4. Like saving a photo as a smaller JPEG: much smaller, slightly less sharp.

On older GPUs like the V100 you use fp16, because there is no bf16 hardware.

*Plain:* the V100 belongs to the older **Volta** generation (2017), which has no circuits for bf16. Qwen3's files store the weights in bf16, so we convert them to fp16 while loading. Both use 2 bytes, so the memory needed stays the same.

### 3. Why is LLM inference usually memory-bound rather than compute-bound?

First, the words. A job is **compute-bound** when calculating is the slow part: it does a lot of maths for each number it reads. A job is **memory-bound** when reading data from memory is the slow part: it reads a lot and does only a little maths with each number. Analogy: a cook with a very fast knife whose ingredients are in the basement. If every dish needs ten trips downstairs, a faster knife does not help: the stairs are the limit.

Generation has two phases. **Prefill** processes the whole prompt in parallel: lots of math per weight, so it is compute-bound. **Decode** makes one token at a time, and for each token the GPU reads every weight but does only a little math with it. So decode speed ≈ memory bandwidth ÷ model size.

*Plain explanation:*

- The **prompt** is everything you send to the model (in our run, 29 tokens). **Prefill** is the model reading the prompt. It can handle all 29 tokens at once ("in parallel"), so each weight it reads is used 29 times. Lots of maths per read, so the calculating is the limit.
- **Decode** is the model writing its answer. It can only write one token at a time, because each new token depends on the one before. For each token it must read all the weights (16 GB for Qwen3-8B), but uses each one only once. Little maths per read, so reading memory is the limit.
- **Memory bandwidth** is how many bytes per second the GPU can read from its memory. The V100 reads about 900 GB per second.
- How to read the formula: if the GPU can read 900 GB per second and each token needs 16 GB read, it can write at most 900 ÷ 16 ≈ 56 tokens per second, however fast it calculates. Like a librarian who must walk through the whole library for every word they write: their writing speed depends on how fast they walk, not how fast they think.
- (We measured only 8.9 tokens/s, because the simple `generate()` function from the **`transformers`** package, the standard Python package for running models, is not built for speed. 56 is the upper limit.)

The fixes all raise the math done per byte read: **batching** many requests together, **quantization** (fewer bytes to read), and **speculative decoding** (check several tokens per read).

*Plain explanation:*

- **Batching:** answer many requests with each read of the weights. Like a bus instead of a car: the trip takes as long, but many people travel. Total tokens per second goes up a lot, though each single answer is not faster.
- **Quantization:** store the weights in fewer bytes. With int4, Qwen3-8B is 4 GB instead of 16 GB, so the limit becomes about 900 ÷ 4 = 225 tokens per second.
- **Speculative decoding:** a small, fast "draft" model guesses the next few tokens, then the big model checks all of those guesses in one read of its weights, the same way prefill handles many tokens at once. If the guesses are right, you get several tokens for the price of one read. Like a student writing a draft answer and the teacher checking several lines in one look.

### 4. What is a token, and why does tokenization matter in practice?

A token is a unit from the model's fixed vocabulary, usually a word or part of a word, built with an algorithm such as BPE. It matters because:

*Plain explanation:* the model has a fixed list of text pieces it knows, called its **vocabulary** (Qwen3 knows about 150,000). Each piece has a number (its ID), because the model only works with numbers. The **tokenizer** is the part that turns text into these numbers and back. In English, one token is about ¾ of a word; for example "unbelievable" might be cut into "un", "believ", "able". **BPE** (byte-pair encoding) is the usual way the vocabulary is built: start from single letters, then repeatedly glue together the pair of pieces that appears most often in a lot of text, until the list is big enough. So common words become one token and rare words are made of several.

- **Cost and limits** are counted in tokens: context windows, API prices, speed.
  - *Plain:* the **context window** is the most tokens a model can look at at once (prompt plus answer). An **API** (application programming interface) is the way a program talks to a model over the internet, and paid ones charge per token, for example a price per million tokens. Speed is measured in tokens per second, like our 8.9 tokens/s.
- **Languages differ:** non-English text and code often need more tokens per word.
  - *Plain:* the vocabulary was built mostly from English text, so English words are often one token, while a Russian or Hindi word may be cut into several. The same sentence then costs more, is slower, and fills the context window faster. Code has many symbols and spaces that also take tokens.
- **Quirks:** models struggle with tasks like counting letters, because they see tokens, not characters.
  - *Plain:* a **character** is one letter or symbol. If "strawberry" reaches the model as two or three token numbers, the model never sees the separate letters, so "how many r's are in strawberry?" is hard for it. Like being asked to count letters in a word you only ever heard spoken.

### 5. How do you make a Python project reproducible?

Declare dependencies in `pyproject.toml` and commit a **lock file** with exact versions (uv, Poetry or pip-tools). Pin the Python version. For system-level things like CUDA, use a container image. Keep data and models out of git, but make them easy to fetch with a script. Then a new machine reaches the same state with one command, like `uv sync`.

*Plain explanation:*

- **Dependencies** are the **packages** (ready-made code written by others, such as PyTorch) that your project needs, plus the packages those need, and so on.
- **`pyproject.toml`** is the project's settings file. It lists the packages and which versions are allowed, for example `torch>=2.6` ("PyTorch 2.6 or newer").
- A **lock file** (ours is `uv.lock`) records the exact version chosen for every package, including dependencies of dependencies. Like a recipe that says "Brand X flour, 500 g" instead of "some flour". To **commit** it means to save it into git (below), so everyone gets the same file.
- **uv**, **Poetry** and **pip-tools** are tools that install packages and write lock files. We use uv.
- **Pin the Python version** = write down exactly which Python to use (we use 3.12), because code can behave differently on another version.
- **CUDA** is NVIDIA's software that lets programs use the GPU. It lives in the operating system, outside Python, so a Python lock file cannot control it. A **container image** (for example a Docker image) is a packed copy of a whole small system: operating system, CUDA and your code. Anyone who runs it gets the exact same setup, like shipping a whole furnished room instead of a list of furniture.
- **Git** is the tool that saves the history of the project. Data and model weights stay out of it because they are huge (our model is 16 GB) and can be downloaded again. A short script that downloads them makes that easy.
- `uv sync` reads the lock file and installs exactly those versions into **`.venv`** (a **virtual environment**: a private folder of packages for this project only). One command, same result on every machine.

### 6. What is the difference between a data warehouse and a data lake?

A **data warehouse** stores cleaned, structured data in a fixed schema, designed for fast SQL analytics (Snowflake, BigQuery, Redshift). The schema is applied when data is written: *schema-on-write*.

*Plain explanation:*

- **Structured data** = data in tables with rows and columns, like a spreadsheet.
- A **schema** is the fixed plan of a table: which columns it has and what type each one is (for example "date", "number", "text"). Like the printed form you must fill in at a doctor's office.
- **SQL** (structured query language) is the standard language for asking questions of tables, for example "total sales per month". **Analytics** = answering business questions with data.
- **Snowflake**, **BigQuery** (Google) and **Redshift** (Amazon) are popular data warehouse products.
- **Schema-on-write:** data is checked and cleaned against the schema *before* it is saved. Bad rows are rejected at the door. Like a library that only accepts books once they are labelled and shelved correctly: slower to add, very fast to find.

A **data lake** stores raw data of any kind (files like Parquet, JSON, images) cheaply in object storage such as S3. The schema is applied when data is read: *schema-on-read*.

*Plain explanation:*

- **Raw data** = data as it arrived, not cleaned yet.
- **Parquet** is a file format for tables that stores data column by column, so it is compact and fast to read. **JSON** is a common text format for data, like `{"name": "Ann", "age": 14}`.
- **Object storage** is cheap cloud storage for files of any kind. **S3** is Amazon's object storage service.
- **Schema-on-read:** anything can be saved; the structure is worked out only when someone reads the data. Like a big storage room where you throw everything in boxes: cheap and fast to add, but you have to sort it each time you look for something.

A **lakehouse** (Delta Lake, Apache Iceberg) adds warehouse features, such as transactions and schema enforcement, on top of lake storage. This is where the industry is heading.

*Plain explanation:*

- A **lakehouse** keeps the cheap files of a lake but adds the rules of a warehouse. **Delta Lake** and **Apache Iceberg** are open table formats that do this: they add a small record next to the files saying which files make up the table and what its schema is.
- A **transaction** is a change that happens completely or not at all. Like a bank transfer: the money must never leave one account without arriving in the other. Without transactions, a crash halfway through a write could leave half-written data.
- **Schema enforcement** = rejecting data that does not match the schema, as a warehouse does.
- So you get cheap storage of a lake and the reliability of a warehouse in one place, which is why companies are moving to it.

*This is the question we asked the LLM in this iteration. Compare its answer with this one.*
