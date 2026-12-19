# Interview questions: Iteration 001

After this iteration you can answer these. Pick two, say your answer out loud in under 2 minutes, then compare with the model answers at the end.

A few words appear in almost every question:

- **LLM** (large language model): a program that has read a huge amount of text and learned one skill, guessing what comes next. Qwen3-8B, the model we run, is one.
- **Token**: a small piece of text (a word, part of a word, a digit or a symbol) that the model reads and writes. Each token has an ID number. In English, 100 words are about 130 tokens.

## AI engineering

### 1. Walk me through how an LLM generates a response, step by step.

*The interviewer wants the full path: from the chat messages you send to the text that comes back.*

### 2. Explain temperature, top-k and top-p. Which settings would you use for SQL generation, and which for a marketing slogan?

*Temperature, top-k and top-p are settings that control how the model picks each next token. **SQL** is the language used to ask a database questions, e.g. "how many trips are there?". A slogan is a short catchy advertising line.*

### 3. How does BPE tokenization work, and what are the trade-offs of a bigger vocabulary?

*Tokenization means cutting text into tokens. **BPE** (byte-pair encoding) is the most common way to build the token dictionary. The **vocabulary** is that dictionary: the list of all tokens the model knows. A **trade-off** is what you win and what you lose with a choice.*

### 4. Why do LLMs hallucinate, and how can you reduce it?

*To **hallucinate** means to give an answer that sounds right but is false.*

### 5. How do you make an LLM's output reproducible?

*Reproducible means: run it again with the same input, get the same output.*

## Data engineering

### 6. You must run an LLM over 10 million documents through a paid API. How do you estimate the cost before you start?

*An **API** (application programming interface) here means a company's online service: your program sends it text, it runs the model and sends back the answer, and you pay per token.*

---

## Model answers

Read these only after you have answered out loud. The words in **bold** are the proper technical terms: use them in a real interview. The plain explanation next to each one is for you, so you understand what you are saying.

### 1. Walk me through how an LLM generates a response, step by step.

1. **Chat template.** A conversation is a list of messages, but the model reads only one long piece of text. The model's **chat template** (its recipe for joining the messages) turns the list into one string with **special tokens**. Special tokens are dictionary entries that are not real text: they mark where each message starts and ends, like `<|im_start|>` and `<|im_end|>` in Qwen.
2. **Tokenizer.** The **tokenizer** (the program that cuts text into tokens and looks up their numbers) turns the string into **token IDs**. Example: "The data warehouse" → `[785, 821, 30112]`.
3. **Prefill.** The model reads all the prompt tokens at once, **in parallel** (at the same time, not one by one), so this part is fast. The model is built from many **layers** (stages the text passes through, one after another). At each layer it computes two lists of numbers for every token, called **keys and values**: notes that later tokens use to "look back" at this one. It saves them in the **KV cache** (K for keys, V for values), so it never has to re-read the prompt from scratch.
4. **Decode loop.** Now the model writes the answer, one token at a time:
   - It outputs a **logit** (a raw score) for every token in its dictionary, about 152,000 scores. Higher score = the model thinks that token fits better next.
   - The scores are divided by the **temperature** (a setting: low makes the favourite win more, high makes the pick more random).
   - **Softmax** (a formula) turns the scores into **probabilities**: chances that are all positive and add up to 100%. Example: scores 3, 2, 1 become about 67%, 24%, 9%.
   - **Top-k** or **top-p** (filters, see question 2) throw away the unlikely tokens.
   - One token is picked, like rolling a loaded die.
   - It is added to the end of the text, and the loop repeats. Each round reuses the KV cache, so only the new token needs fresh work.
5. **Stop.** The loop stops when the model writes the **end-of-turn token** (`<|im_end|>` for Qwen, its way of saying "I'm done"), or when it hits the **token limit** (`max_new_tokens`, the longest answer allowed). The tokenizer then turns the IDs back into text.

Why this matters: decode is one trip through the model per token. That is why long answers are slow, and why "time to first token" (mostly prefill) and "tokens per second" (decode speed) are two separate speed numbers.

### 2. Explain temperature, top-k and top-p. Which settings would you use for SQL generation, and which for a marketing slogan?

**Temperature** divides the logits (the raw scores) before softmax.
- Below 1 makes the output **sharper** and more predictable: the gaps between scores grow, so the favourite wins more often.
- Above 1 makes it **flatter** and more random: the gaps shrink, so unlikely tokens get picked more.
- Example from our run on Qwen3-8B, next word after "The most popular database for analytics is": ` SQL` had 84.8% at temperature 0.2, 9.9% at 1.0, and only 0.7% at 2.0. The favourite stays the favourite; only its share changes.

**Top-k** keeps only the k most likely tokens and throws away the rest. With k = 40, only the top 40 tokens can ever be picked, however sure or unsure the model is.

**Top-p** (also called **nucleus sampling**) keeps the smallest set of tokens whose probabilities add up to p. So it **adapts to how sure the model is**. Example with p = 0.9: chances are SQL 50%, Postgres 30%, Excel 15%, then thousands of tiny ones. Keep SQL (50%), add Postgres (80%), add Excel (95%, past 90%), stop. If the model were 95% sure of one token, only that one token would be kept.

Why filter at all? There are about 150,000 tokens, and almost all are wrong in any given spot. Each has a tiny chance, but together they add up to a lot (the **long tail**). Without a filter, the die sometimes lands on nonsense, and the text goes off the rails.

For **SQL**, use **temperature 0**, also called **greedy decoding**: always take the single most likely token, no dice roll. A query has one right answer, so you want the most likely, correct one. It also makes the output **repeatable** (same input, same output).

For a **slogan**, use something like **temperature 0.8–1.0 with top-p 0.9–0.95**. The temperature gives **variety** (a different idea each time). Top-p cuts off the long tail, so you get variety **without nonsense**.

### 3. How does BPE tokenization work, and what are the trade-offs of a bigger vocabulary?

**How BPE works.** A **byte** is the smallest unit a computer stores text in; there are only 256 different bytes (an English letter is 1 byte, a Russian letter 2).
1. BPE starts with a dictionary of **single bytes**.
2. It counts which **adjacent pair** (two pieces standing next to each other) appears most often in the **training text** (the huge pile of text used to build it). For example `t` + `h`.
3. It **merges** that pair into a new token, `th`, and adds it to the dictionary.
4. It repeats (`th` + `e` → `the`, and so on) until the vocabulary reaches a target size, e.g. **150k** (150,000; Qwen3 has about 151,000).

Result: common words become one token, rare words stay as several pieces. Because it starts from bytes, any text can be written, even emojis or made-up words. Nothing is ever "unknown".

**A bigger vocabulary** packs text into **fewer tokens**. That gives:
- **Cheaper and faster per word**: you pay per token, and the model writes one token per step.
- **More fits in the context**: the **context window** (the most tokens the model can handle at once) holds more words.
- **Better coverage of other languages**: more of their words get their own entry instead of being cut into many pieces. In our test, "The data warehouse is ready." was 6 tokens in English but 9 in Russian.

**The costs:**
- **Larger embedding and output layers.** The **embedding layer** is the model's first step: a table that turns each token ID into a list of numbers. The **output layer** is the last step: it gives one score per token. Both have one row per dictionary entry, so a bigger dictionary means more weights (the learned numbers inside the model): **more memory and more compute per token** (more maths for every token).
- **Rare tokens get less training.** With more entries, each one appears less often in the training text, so the model learns it less well.

### 4. Why do LLMs hallucinate, and how can you reduce it?

**Why.** The model is trained to produce **likely** text, not **true** text. When it does not know the facts, a fluent wrong answer is still likely text, so it writes it. Example from our run: asked for "the most popular database for analytics", Qwen's top answer was "SQL". But SQL is a language, not a database. "SQL" simply appears often in sentences like that.

**Ways to reduce it:**
- **Grounding**: give the model the real facts instead of letting it guess. Two ways:
  - **RAG** (retrieval-augmented generation): first search your documents, then paste the relevant parts into the prompt, so the model answers from them. Like an open-book exam.
  - **Tools**: let the model call real programs. Example: run a real SQL query on the database instead of guessing the numbers. A model that can do this is called an **agent**.
- **Ask for citations** (the source for each claim) and **check that they are real**, because the model can invent sources too.
- **Let it say "I don't know"**: write in the prompt that this is an allowed answer. Otherwise it tries to answer anyway.
- **Lower temperature** for factual tasks, so it sticks to its most likely answer instead of rolling for unlikely ones.
- **Evaluate**: build a **test set** (questions where you know the right answer), measure the **hallucination rate** (what share of answers are false, e.g. 6 out of 100 = 6%), and track it every time you change the model or prompt.

### 5. How do you make an LLM's output reproducible?

- Use **greedy decoding** (temperature 0: always take the top token, no randomness), **or a fixed random seed**. A **seed** is the starting number for the random-number generator. Same seed = the same "random" dice rolls every time, like shuffling a deck in exactly the same way.
- **Pin the model version and the prompt**: always use exactly the same model (e.g. `Qwen3-8B`, not "the latest") and the same prompt text. **Log both** (save them with each result), so you can see later what produced an answer.
- **Know the limit.** GPUs (the graphics cards that do the model's maths) use **floating-point** numbers: numbers with limited decimal places, so tiny rounding happens. When a server runs your request together with other users' requests (**batching**), the order of the maths can change, and the rounding with it. Very rarely, this flips which token is on top, and the rest of the answer changes from there. That is why paid APIs **rarely promise exact determinism** (exactly the same output every time).
- **For tests, compare meaning or structure, not exact strings.** Example: instead of checking the SQL text letter by letter, run it and check that the result is right, or check that a JSON answer has the right fields.

### 6. You must run an LLM over 10 million documents through a paid API. How do you estimate the cost before you start?

1. Take a **random sample**, e.g. **1,000 documents**, covering **all languages and sizes**. Random, so it looks like the whole set. All languages, because other languages cost more tokens.
2. **Tokenize** the sample with **the model's own tokenizer** (each model cuts text differently) to get the **average input tokens** per document. Add the tokens of the **prompt template** (your fixed instructions, sent with every document).
3. Estimate the **output tokens** per document (the length of the model's answer) by actually **running the sample** through the model.
4. Compute the cost:

   ```
   Cost ≈ 10M × (input tokens × input price + output tokens × output price)
   ```

   - **10M** = 10 million documents.
   - **input tokens** = average tokens you send per document (document + prompt).
   - **output tokens** = average tokens the model writes back per document.
   - **input price** / **output price** = what the API charges per token. Prices are usually listed per million tokens.

   **Example** with made-up but realistic numbers: 1,000 input tokens and 200 output tokens per document; $0.50 per million input tokens and $2.00 per million output tokens.
   - Input: 10M × 1,000 = 10 billion tokens = 10,000 million × $0.50 = **$5,000**.
   - Output: 10M × 200 = 2 billion tokens = 2,000 million × $2.00 = **$4,000**.
   - Total ≈ **$9,000**.

   Note: **output tokens are usually several times more expensive** than input tokens (here 4 times), because the model writes them one by one. So 200 output tokens cost almost as much as 1,000 input tokens.
5. **Add a margin for retries** (some requests fail and must be sent again), e.g. +10%. Then **look for savings**:
   - **Prompt caching**: the API remembers the part of the prompt that is the same every time (your instructions) and charges less for it.
   - **Batch APIs**: you send all the work at once and accept waiting hours instead of seconds; this is **often about 50% cheaper**.
   - **Filter documents that don't need the LLM**: e.g. empty or duplicate documents, or ones a simple rule can handle.
   - **A smaller model**: cheaper per token, often good enough for simple tasks. Test its quality on the sample first.
