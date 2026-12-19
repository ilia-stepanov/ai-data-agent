# Interview questions: Iteration 001

After this iteration you can answer these. Pick two, say your answer out loud in under 2 minutes, then compare with the model answers at the end.

## AI engineering

### 1. Walk me through how an LLM generates a response, step by step.

### 2. Explain temperature, top-k and top-p. Which settings would you use for SQL generation, and which for a marketing slogan?

### 3. How does BPE tokenization work, and what are the trade-offs of a bigger vocabulary?

### 4. Why do LLMs hallucinate, and how can you reduce it?

### 5. How do you make an LLM's output reproducible?

## Data engineering

### 6. You must run an LLM over 10 million documents through a paid API. How do you estimate the cost before you start?

---

## Model answers

Read these only after you have answered out loud.

### 1. Walk me through how an LLM generates a response, step by step.

1. The conversation is formatted with the model's **chat template** into one string with special tokens.
2. The **tokenizer** turns the string into token IDs.
3. **Prefill:** the model processes all prompt tokens in parallel and stores each layer's keys and values in the **KV cache**.
4. **Decode loop:** the model outputs **logits** for the next token. They are scaled by temperature, turned into probabilities with softmax, filtered by top-k or top-p, and one token is picked. It is appended to the input and the loop repeats, reusing the KV cache.
5. The loop stops at an end-of-turn token or at the token limit, and the tokenizer turns the IDs back into text.

### 2. Explain temperature, top-k and top-p. Which settings would you use for SQL generation, and which for a marketing slogan?

**Temperature** divides the logits before softmax: below 1 makes the output sharper and more predictable, above 1 flatter and more random. **Top-k** keeps only the k most likely tokens. **Top-p** keeps the smallest set of tokens whose probabilities add up to p, so it adapts to how sure the model is.

For **SQL**, use temperature 0 (greedy): you want the single most likely, correct query, and it makes the output repeatable. For a **slogan**, use something like temperature 0.8–1.0 with top-p 0.9–0.95, to get variety without nonsense.

### 3. How does BPE tokenization work, and what are the trade-offs of a bigger vocabulary?

BPE starts with single bytes, counts which adjacent pair appears most often in the training text, merges it into a new token, and repeats until the vocabulary reaches a target size, e.g. 150k.

A **bigger vocabulary** packs text into fewer tokens: cheaper and faster per word, more fits in the context, and better coverage of other languages. The costs: larger embedding and output layers (more memory, more compute per token), and rare tokens get less training.

### 4. Why do LLMs hallucinate, and how can you reduce it?

The model is trained to produce *likely* text, not *true* text. When it lacks the facts, a fluent wrong answer is still likely text.

Ways to reduce it:
- **Grounding:** give it the facts with RAG or tools (e.g. run real SQL instead of guessing numbers).
- **Ask for citations** and check that they are real.
- **Let it say "I don't know"** in the prompt.
- **Lower temperature** for factual tasks.
- **Evaluate:** measure the hallucination rate on a test set and track it.

### 5. How do you make an LLM's output reproducible?

Use greedy decoding (temperature 0) or a fixed random seed. Pin the model version and the prompt, and log both. Know the limit: GPU floating-point math and batching with other requests can still cause rare differences, so APIs rarely promise exact determinism. For tests, compare meaning or structure rather than exact strings.

### 6. You must run an LLM over 10 million documents through a paid API. How do you estimate the cost before you start?

1. Take a **random sample**, e.g. 1,000 documents, covering all languages and sizes.
2. **Tokenize** it with the model's tokenizer to get the average input tokens per document, plus the prompt template.
3. Estimate the **output tokens** per document by running the sample.
4. Cost ≈ 10M × (input tokens × input price + output tokens × output price). Output tokens are usually several times more expensive.
5. Add a margin for retries, and look for savings: prompt caching, batch APIs (often about 50% cheaper), filtering documents that don't need the LLM, or a smaller model.
