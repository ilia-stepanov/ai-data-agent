# Iteration 001: Tokens and generation

**Goal:** see exactly what goes into an LLM and what comes out, one token at a time.

**You will learn:** how tokenizers split text, what a chat prompt really looks like, what logits are, and how temperature and top-p change the output.

| Step | Time |
|---|---|
| [Quiz before](quiz-before.md) | 5 min |
| [Theory](theory.md) | 5 min |
| Build (below) | 10 min |
| [Quiz after](quiz-after.md) | 5 min |
| [Interview questions](interview-questions.md) | 5 min |

## Build

### 1. Look at tokens (4 min)

```bash
uv run python scripts/explore_tokens.py
```

This runs on the CPU. A tokenizer is a lookup algorithm, not a neural network. Read [`scripts/explore_tokens.py`](../../../scripts/explore_tokens.py).

What you will see:

```
 28 chars ->  6 tokens  The |  data |  warehouse |  is |  ready | .
 21 chars ->  8 tokens  مست | ود | ع |  البيانات |  ج | اه | ز | .
 24 chars ->  9 tokens  Х | р | ани | ли | ще |  данных |  готов | о | .
 10 chars ->  3 tokens  str | aw | berry
 19 chars -> 19 tokens  2 | 0 | 2 | 6 | - | 1 | 2 | ...
```

Notice:

- **The same sentence costs more tokens in Arabic and Russian.** The tokenizer learned its pieces mostly from English text, so other languages get split into smaller pieces. More tokens means higher cost, slower answers and less room in the context window.
- **"strawberry" is 3 tokens.** The model never sees the letters, which is why LLMs struggle to count the r's.
- **Each digit is its own token.** Qwen does this on purpose, so numbers are always split the same way, which helps with arithmetic.
- **A space belongs to the token after it** (` data`, ` warehouse`).

**Your turn:** add a sentence of your own to `SAMPLES`. Guess the token count first, then run it.

### 2. See the real prompt (2 min)

The end of the output shows what the model receives for a system message plus a user message:

```
<|im_start|>system
You are a SQL expert.<|im_end|>
<|im_start|>user
How many trips are there?<|im_end|>
<|im_start|>assistant
<think>

</think>
```

There are no "messages" inside the model, just one string with special tokens. When the model writes `<|im_end|>`, generation stops. The empty `<think></think>` is how `enable_thinking=False` works: the reasoning section is filled in as empty, so the model goes straight to the answer.

### 3. Look inside one generation step (6 min)

```bash
CUDA_VISIBLE_DEVICES=0 uv run python scripts/next_token.py
```

Read [`scripts/next_token.py`](../../../scripts/next_token.py). One forward pass of the model returns a **logit**, a raw score, for every token in the vocabulary. Then:

```
logits  ->  divide by temperature  ->  softmax  ->  probabilities  ->  keep top-p  ->  pick one
```

What you will see for *"The most popular database for analytics is"*:

| Next token | Temperature 0.2 | Temperature 1.0 | Temperature 2.0 |
|---|---|---|---|
| ` SQL` | 84.8% | 9.9% | 0.7% |
| ` Oracle` | 4.0% | 5.4% | 0.5% |
| ` MySQL` | 0.7% | 3.8% | 0.4% |

- **Low temperature** sharpens the distribution: the top token takes almost everything.
- **High temperature** flattens it: 150,000 unlikely tokens together win most of the probability.

Then the script generates text three ways:

- **Greedy** (`do_sample=False`): the same text every run.
- **Temperature 0.7, top-p 0.9**: varied but sensible (MySQL, Oracle, PostgreSQL).
- **Temperature 1.5, no top-p**: nonsense in random languages. Top-p cuts off the long tail of unlikely tokens, and this run had nothing to cut it.

Notice also that the model said " SQL", which is a language, not a database. The model predicts likely *text*, not true *facts*. That is where hallucinations come from.

### 4. Experiment (3 min)

Pick one:

- Change `PROMPT` to the start of a SQL query, e.g. `"SELECT passenger_count, avg(tip_amount) FROM trips GROUP BY"`. Is the model more confident?
- Add a setting with `top_k=5` and compare it with top-p.

### 5. Commit

```bash
git add -A
git commit -m "Iteration 001: tokens and generation"
git push
```

## What you built

- A script that shows how text becomes tokens, and what a chat prompt really is
- A script that shows the probabilities behind each generated token

**For the agent:** when the agent writes SQL in later iterations, we will use temperature 0 (greedy). SQL needs the most likely answer, not a creative one.

**Next:** Iteration 002, Attention from scratch. See the [roadmap](../../../ROADMAP.md).
