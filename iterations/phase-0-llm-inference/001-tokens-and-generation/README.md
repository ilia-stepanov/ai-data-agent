# Iteration 001: Tokens and generation

**Goal:** see exactly what goes into a language model and what comes out, one token at a time.

**You will learn:** how text is cut into tokens, what a chat prompt really looks like inside, what logits (the model's raw scores) are, and how temperature and top-p change the answer.

**Words you need first:**

- **LLM** (large language model): a program that learned from lots of text to guess what comes next. We use **Qwen3-8B**, running on our own server.
- **Token:** a small piece of text (a word, part of a word, a digit) that the model reads and writes as one unit. Every token has a number, its **token ID**.
- **Tokenizer:** the program that cuts text into tokens and turns them into numbers, and back again.
- **Prompt:** everything we send to the model.
- **GPU / CPU:** the graphics card that runs the model / the computer's main processor.

| Step | Time |
|---|---|
| [Quiz before](quiz-before.md) | 5 min |
| [Theory](theory.md) | 5 min |
| Build (below) | 10 min |
| [Quiz after](quiz-after.md) | 5 min |
| [Interview questions](interview-questions.md) | 5 min |

## Build

Type the commands in the terminal, inside the project folder (`cd ~/ai-data-agent`). `uv run python <file>` runs a Python file with the project's installed packages (see Iteration 000).

### 1. Look at tokens (4 min)

```bash
uv run python scripts/explore_tokens.py
```

This runs on the CPU, without a GPU. A tokenizer is a simple lookup in a dictionary of pieces, not a neural network, so it needs no heavy maths. Read [`scripts/explore_tokens.py`](../../../scripts/explore_tokens.py).

What you will see (each line: number of characters → number of tokens, then the tokens separated by `|`):

```
 28 chars ->  6 tokens  The |  data |  warehouse |  is |  ready | .
 21 chars ->  8 tokens  مست | ود | ع |  البيانات |  ج | اه | ز | .
 24 chars ->  9 tokens  Х | р | ани | ли | ще |  данных |  готов | о | .
 10 chars ->  3 tokens  str | aw | berry
 19 chars -> 19 tokens  2 | 0 | 2 | 6 | - | 1 | 2 | ...
```

Notice:

- **The same sentence costs more tokens in Arabic and Russian.** The tokenizer's dictionary was built mostly from English text, so it has long English pieces (` warehouse` is one token) and only short Arabic and Russian ones. More tokens means you pay more, wait longer and fit less text into the **context window** (the most text the model can handle at once).
- **"strawberry" is 3 tokens.** The model never sees the letters, only three numbers. That is why LLMs struggle to count the r's in it.
- **Each digit is its own token.** Qwen does this on purpose, so every number is built from the same 10 pieces in the same way, which helps with arithmetic.
- **A space belongs to the token after it** (` data`, ` warehouse`).

**Your turn:** add a sentence of your own to the `SAMPLES` list in the script. Guess the token count first, then run it.

### 2. See the real prompt (2 min)

A chat app shows separate messages, but the model only reads one long piece of text. The end of the output shows that text for a **system** message (background instructions from the developer) plus a **user** message (the question):

```
<|im_start|>system
You are a SQL expert.<|im_end|>
<|im_start|>user
How many trips are there?<|im_end|>
<|im_start|>assistant
<think>

</think>
```

- `<|im_start|>` and `<|im_end|>` are **special tokens**: markers that are not real text but show where each message starts and ends. The recipe that turns messages into this text is the **chat template**.
- When the model writes `<|im_end|>`, its answer is finished and generation stops.
- The empty `<think></think>` is how `enable_thinking=False` works. Qwen3 normally writes its reasoning between these tags before answering. Here the reasoning section is already filled in, as empty, so the model goes straight to the answer.

### 3. Look inside one generation step (6 min)

```bash
CUDA_VISIBLE_DEVICES=0 uv run python scripts/next_token.py
```

(`CUDA_VISIBLE_DEVICES=0` lets the program use only GPU number 0, so the other GPUs stay free.)

Read [`scripts/next_token.py`](../../../scripts/next_token.py). Each time the model runs once over the text (a **forward pass**), it gives back a **logit** for every token in its dictionary: a raw score, where higher means "more likely to come next". Then:

```
logits  ->  divide by temperature  ->  softmax  ->  probabilities  ->  keep top-p  ->  pick one
```

- **Temperature:** a number all scores are divided by. Low (like 0.2) makes the favourite even more likely; high (like 2.0) makes all tokens more equal.
- **Softmax:** a formula that turns the scores into **probabilities** (chances in %) that add up to 100%.
- **Top-p:** keep only the most likely tokens until their chances add up to p (for example 90%), and throw away the rest.
- **Pick one:** choose a token at random, weighted by the chances, like rolling a loaded die. This is called **sampling**.

What you will see for *"The most popular database for analytics is"* (the chance of each next token):

| Next token | Temperature 0.2 | Temperature 1.0 | Temperature 2.0 |
|---|---|---|---|
| ` SQL` | 84.8% | 9.9% | 0.7% |
| ` Oracle` | 4.0% | 5.4% | 0.5% |
| ` MySQL` | 0.7% | 3.8% | 0.4% |

- **Low temperature** makes the chances sharper: the top token takes almost everything.
- **High temperature** flattens them: 150,000 unlikely tokens, each with a tiny chance, together win most of the probability. This crowd of unlikely tokens is called the **long tail**.
- The order never changes: ` SQL` is the favourite at every temperature.

Then the script writes text three ways:

- **Greedy** (`do_sample=False`): no dice roll, always the top token. The same text every run.
- **Temperature 0.7, top-p 0.9**: varied but sensible (MySQL, Oracle, PostgreSQL).
- **Temperature 1.5, no top-p**: nonsense in random languages. Top-p cuts off the long tail of unlikely tokens, and this run had nothing to cut it.

Notice also that the model said " SQL", which is a language for asking databases questions, not a database. The model predicts likely *text*, not true *facts*. That is where **hallucinations** (answers that sound right but are false) come from.

### 4. Experiment (3 min)

Pick one:

- Change `PROMPT` to the start of a SQL query, e.g. `"SELECT passenger_count, avg(tip_amount) FROM trips GROUP BY"`. (SQL is the language for asking databases questions; this one asks for the average tip per number of passengers.) Is the model more confident about the next token?
- Add a setting with `top_k=5` (keep only the 5 most likely tokens) and compare it with top-p.

### 5. Commit

Save a snapshot of your work in git (the project's history) and upload it:

```bash
git add -A
git commit -m "Iteration 001: tokens and generation"
git push
```

## What you built

- A script that shows how text becomes tokens, and what a chat prompt really is
- A script that shows the chances behind each token the model writes

**For the agent:** the **agent** we are building is an LLM that can use tools, such as running SQL on a real database. When it writes SQL in later iterations, we will use temperature 0 (greedy). SQL needs the most likely answer, not a creative one.

**Next:** Iteration 002, Attention from scratch. See the [roadmap](../../../ROADMAP.md).
