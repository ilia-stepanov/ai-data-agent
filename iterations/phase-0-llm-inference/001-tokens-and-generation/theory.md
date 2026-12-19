# Theory: Iteration 001

How a language model reads text, and how it picks each next word. No background needed: every new word is explained the first time it appears.

**Quick reminder.** An **LLM** (large language model) is a program that has read a huge amount of text and learned one skill: given some text, guess what comes next. Qwen3-8B, the model we run, is one of them. ("8B" means it has 8 billion numbers inside it, called **weights**, that it learned during training.)

## 1. Tokens: how the model sees text

A model can only work with numbers, not letters. So before the model sees your text, the text is cut into small pieces called **tokens**, and each piece is replaced by its number, called a **token ID**.

Think of a giant dictionary where every entry has a number. The dictionary is called the **vocabulary**. Qwen3's vocabulary has about 151,000 entries. An entry can be a whole word (` warehouse`), part of a word (`berry`), a single letter, a digit or a punctuation mark.

The program that does the cutting and numbering is the **tokenizer**. It works in both directions: text → numbers before the model, numbers → text after it.

```
text:       "The data warehouse"
tokens:     ["The", " data", " warehouse"]
token IDs:  [785, 821, 30112]
```

**Rules of thumb**

- In English, one token is about ¾ of a word, or about 4 letters. So 100 words ≈ 130 tokens.
- Everything about an LLM is measured in tokens, not words: the price you pay, the speed, and how much text it can handle at once.
- The tokenizer is not "smart". It is a simple lookup: find the pieces in the dictionary, write down their numbers. It does not need a **GPU** (the graphics card that does the heavy maths for the model). An ordinary **CPU** (the computer's main processor) does it in a blink. Only the model itself needs the GPU.

**Four things you can see when you look at tokens**

1. **Other languages cost more tokens.** The dictionary was built from training text that was mostly English. So English words often have their own entry (` warehouse` is one token), while Arabic or Russian words get cut into small pieces. In our test, the same sentence "The data warehouse is ready." was 6 tokens in English, 8 in Arabic (even though the Arabic had fewer characters) and 9 in Russian. More tokens means you pay more, wait longer, and fit less text.

2. **The model does not see letters.** "strawberry" arrives as three pieces, `str | aw | berry`, which are just three numbers to the model. Ask it "how many r's are in strawberry?" and it has to *remember* how each piece is spelled, the way you might remember that the number 7 is spelled "s-e-v-e-n". It often has not learned that well, so it gets the answer wrong.

3. **Digits are cut one by one.** In Qwen (and Llama 3), every digit is its own token. The date "2026-12-19 12:27:33" became 19 tokens, one per character. Why? Imagine "2026" were one token but "2027" were split into "20" + "27". The model would see similar numbers in completely different shapes, which makes maths harder to learn. One digit per token keeps numbers consistent.

4. **The space goes with the next word.** The token is ` data` (space + data), not `data` plus a separate space.

## 2. How the dictionary is built: BPE

The most common way to build a token dictionary is **BPE** (byte-pair encoding). A **byte** is the smallest unit a computer stores text in: an English letter is 1 byte; an Arabic or Russian letter is 2 bytes. There are only 256 different bytes.

BPE works like this:

1. Start with a tiny dictionary: just the 256 bytes.
2. Read a huge pile of text and find the two pieces that stand next to each other most often. For example, `t` followed by `h`.
3. Glue them into a new entry, `th`, and add it to the dictionary.
4. Repeat: maybe `th` + `e` → `the`, then ` ` + `the` → ` the`... Stop when the dictionary is as big as you want (about 151,000 for Qwen3).

Result: common words become one token; rare words stay as several pieces. And because everything starts from bytes, *any* text can be written with this dictionary, even a made-up word or an emoji. Nothing is ever "unknown".

**Why does the model give 151,936 scores when the dictionary has 151,669 tokens?** (We will see "scores" in section 4.) GPUs calculate fastest when sizes are round numbers in computer terms, such as multiples of 64 or 128. 151,936 = 128 × 1,187. So the designers made the output a bit bigger than needed, a little like buying a box with spare compartments. The extra 267 slots are never used, and the model learned to give them very low scores.

**Big dictionary or small one?**

| Bigger vocabulary | Smaller vocabulary |
|---|---|
| Text becomes fewer tokens: cheaper, faster, more fits in | Text becomes more tokens |
| The model needs more weights to handle all the entries | The model is a bit smaller |
| Rare entries are seen less often in training, so the model knows them less well | Every entry is seen many times and well learned |

Other dictionary-building methods you may hear about: **WordPiece** (used by BERT) and **SentencePiece / Unigram** (used by T5 and Llama 2). The idea is similar.

## 3. Special tokens and the chat format

**Special tokens** are dictionary entries that are not real text. They are like punctuation for the conversation: they mark where things start and end. Qwen uses:

- `<|im_start|>`: a message starts here
- `<|im_end|>`: a message ends here
- `<|endoftext|>`: the whole text ends here

When you chat with a model, you send a list of messages. But the model only reads one long piece of text. A **chat template** is the recipe that turns the list of messages into that one piece of text. For Qwen it looks like this:

```
<|im_start|>system
You are a SQL expert.<|im_end|>
<|im_start|>user
How many trips are there?<|im_end|>
<|im_start|>assistant
```

Every message has a **role**: who is speaking.

- **system**: background instructions from the app developer ("You are a SQL expert"). The **system prompt** is simply this first message.
- **user**: the person asking.
- **assistant**: the model.

Important points:

- Every model family has its own template. Use the wrong one and the answers get worse, like writing a letter in the wrong form so the office misreads it.
- The model stops writing when it outputs the **end-of-turn** token (`<|im_end|>` for Qwen), the way you stop talking when you have finished your sentence.
- **`add_generation_prompt=True`** adds the last line, `<|im_start|>assistant`, to the text. It is like writing "Assistant:" and leaving the rest blank: the next thing the model writes is its answer.

**Base model vs instruct model**

- A **base model** has only been trained to continue text. Give it "Once upon a time" and it writes a story. It is not trying to help you.
- An **instruct model** (also called a **chat model**) was trained further on conversations in the chat format, so it learned to act as a helpful assistant.

But an instruct model only acts like an assistant *inside its chat format*. Send it plain text without the template and it goes back to just continuing text. When we sent Qwen the raw sentence "The most popular database for analytics is", one run continued with "True or False?", as if it were writing a school quiz. There was no assistant turn, so it simply guessed what kind of document this text came from.

**Thinking mode and prefilling**

Qwen3 can "think out loud" before answering: it writes its reasoning between `<think>` and `</think>`, then the answer. To switch this off, you pass `enable_thinking=False`. The template then adds an *empty* think section to the end of the prompt:

```
<|im_start|>assistant
<think>

</think>
```

The model learned that the answer always comes after `</think>`. Since the thinking section is already there (and empty), it goes straight to the answer.

Writing the beginning of the model's reply yourself like this is called **prefilling**. It is a common trick to steer the model. Another example: start the reply with `{` and the model will most likely continue with JSON.

## 4. How the model picks the next token

Each time the model runs once over the text (this is called a **forward pass**), it gives back a **logit** for every entry in the dictionary: about 152,000 numbers. A logit is a raw score: the higher it is, the more the model thinks this token should come next. Logits can be any number, even negative, so they are not percentages yet.

Then a few steps turn those scores into one chosen token:

```
logits ─► divide by temperature ─► softmax ─► probabilities ─► top-k / top-p filter ─► pick one token
```

**Softmax** is a formula that turns any list of scores into **probabilities** (chances): every one becomes positive, and together they add up to 1 (100%). Bigger scores get much bigger chances.

```
P(token i) = e^(logit_i / T) / Σ e^(logit_j / T)
```

How to read it: `e` is a special number (about 2.718); `e^x` grows very fast as `x` grows. `Σ` means "add up over all tokens". So: take each score, make it positive and stretched with `e^`, then divide by the total so everything adds up to 1. `T` is the temperature, explained next.

**Example** with only three tokens:

| Token | Logit | Probability after softmax (T = 1) |
|---|---|---|
| ` SQL` | 3.0 | 67% |
| ` Postgres` | 2.0 | 24% |
| ` Excel` | 1.0 | 9% |

**The settings that control the pick**

| Setting | What it does | Typical value |
|---|---|---|
| **Temperature (T)** | All logits are divided by T. Small T (below 1) makes the favourite even more likely. Big T (above 1) evens the chances out | 0 for SQL and data extraction; 0.7–1.0 for creative writing |
| **Top-k** | Keep only the k most likely tokens, throw away the rest | 20–50 |
| **Top-p** (also called **nucleus sampling**) | Keep the most likely tokens, adding them one by one until their chances add up to p | 0.9–0.95 |
| **Greedy** (`do_sample=False`) | No dice roll: always take the most likely token | Tasks with one right answer |
| **Max new tokens** | The longest answer allowed, in tokens. Writing stops there | Depends on the task |
| **Repetition penalty** | Lowers the scores of tokens already used, so the model repeats itself less | 1.0–1.2 |

**Sampling** means picking a token at random, but weighted by the probabilities, like rolling a loaded die. A token with 67% chance wins about 2 rolls in 3.

**Top-p example.** Chances are: ` SQL` 50%, ` Postgres` 30%, ` Excel` 15%, and then thousands of tokens with tiny chances. With top-p = 0.9: keep ` SQL` (50%), add ` Postgres` (now 80%), add ` Excel` (now 95%, past 90%), stop. Only those three can be picked. When the model is very sure, the kept set may be a single token; when unsure, it may be hundreds. Top-k, by contrast, always keeps exactly k tokens. If you set both, both filters apply.

**What temperature changes, and what it doesn't.** Dividing all scores by the same number never changes their *order*: the favourite stays the favourite. It only changes how far apart the chances are. Measured on Qwen3-8B for *"The most popular database for analytics is"*:

| Next token | T = 0.2 | T = 1.0 | T = 2.0 |
|---|---|---|---|
| ` SQL` | 84.8% | 9.9% | 0.7% |
| ` Oracle` | 4.0% | 5.4% | 0.5% |

At T = 0.2 the gaps between scores got 5 times bigger, so ` SQL` dominates. At T = 2.0 the gaps were halved, so the chances spread out over all 150,000 tokens and even the favourite has less than 1%.

**The long tail.** In any given spot, almost all of the 150,000 tokens are wrong: Chinese characters, code symbols, random word pieces. Each one has a tiny chance. This crowd of unlikely tokens is called the **long tail**. One tiny chance does not matter, but 150,000 tiny chances added together can be most of the total, especially at high temperature. So when the model rolls the die over the whole dictionary, it often lands on nonsense. And once one nonsense token is in the text, the next guesses build on it and the text goes completely off the rails. That is what we saw at temperature 1.5 without top-p: random words in random languages. **Top-p and top-k fix this by cutting off the tail** before the roll.

**Greedy always gives the same answer**, because there is no dice roll: the same text always gives the same scores, and the top one is always picked. A small caveat: GPUs do maths with **floating-point numbers** (numbers with a limited number of decimal places, so tiny rounding happens). When a server processes many users' requests together (**batching**), the order of the maths can change, and the rounding with it. Very rarely, that flips which token is on top.

## 5. One token at a time

The model writes **one token at a time**. Each new token is added to the text, and then the whole thing goes back into the model to guess the next one. This is called **autoregressive** generation ("auto" = self, "regressive" = feeding back: the model feeds its own output back in).

```
prompt                         -> " SQL"
prompt + " SQL"                -> ","
prompt + " SQL,"               -> " but"
...until the end-of-turn token or the max_new_tokens limit
```

That is why a long answer takes longer than a short one: every token is one more trip through the model.

Generation has two phases:

- **Prefill:** the model reads your whole prompt in one go. All tokens are processed at the same time (**in parallel**), so this is fast. While reading, it saves notes about every token in memory, called the **KV cache**, so it never has to re-read the prompt from scratch.
- **Decode:** the model writes the answer, one token after another (**sequentially**, which cannot be done in parallel, since each token needs the previous one). This is the slow part. The limit is not the maths but how fast the GPU can read the model's 8 billion weights from its memory for every single token (**memory bandwidth**, from Iteration 000).

Two speed numbers come from this:

- **TTFT** (time to first token): how long until the first word appears. Mostly the prefill.
- **Tokens per second**: how fast the rest of the answer streams out. That is the decode speed.

## 6. Why this matters for our data agent

An **agent** is an LLM that can also use **tools**: for example, run a SQL query on a real database and read the result.

- **Hallucination.** The model picks *likely* tokens, not *true* ones. When we asked for "the most popular database for analytics", the top answer was " SQL". But SQL is a *language* for asking databases questions, not a database. The model wrote it because "SQL" often appears in sentences like this. A **hallucination** is exactly that: an answer that sounds right but is false. Agents fight it by letting the model look up real data with tools instead of guessing.
- **Steps with one right answer** (writing SQL, calling a tool, producing JSON) use temperature 0, so the output is predictable.
- **Context window.** This is the largest number of tokens the model can handle at once, counting your prompt *and* its answer together. A 32k window (32,000 tokens) is not 32,000 words: how many words fit depends on the language and the text. In an agent, the system prompt, the tool descriptions, the chat history and any looked-up data all have to fit in that one budget.

## Key terms

| Term | Meaning |
|---|---|
| **Token** | A small piece of text (word, part of a word, digit, symbol) that the model reads and writes, with its own ID number |
| **Vocabulary** | The fixed dictionary of all tokens a model knows, about 151,000 for Qwen3 |
| **Tokenizer** | The program that cuts text into tokens and turns them into ID numbers, and back |
| **BPE** | Byte-pair encoding: builds the token dictionary by starting from single bytes and repeatedly gluing together the pair that appears most often |
| **Byte** | The smallest unit of stored text; there are 256 different ones |
| **Special token** | A dictionary entry that is not real text but marks structure, like the end of a message |
| **Chat template** | The model's recipe for turning a list of messages into one piece of text |
| **Role** | Who wrote a message: system, user or assistant |
| **System prompt** | The first message, with background instructions from the developer |
| **Base / instruct model** | A model that only continues text / a model further trained to act as an assistant in chat format |
| **Prefilling** | Writing the start of the model's reply yourself, to steer what it writes |
| **Forward pass** | One run of the model over the text, producing scores for the next token |
| **Logit** | The model's raw score for one possible next token; higher means more likely |
| **Softmax** | A formula that turns scores into chances that are all positive and add up to 100% |
| **Sampling** | Picking the next token at random, weighted by the chances, like a loaded die |
| **Temperature** | A number all scores are divided by: low makes the favourite win more, high makes picks more random |
| **Top-k / top-p** | Keep only the k most likely tokens / keep the most likely tokens until their chances add up to p |
| **Greedy decoding** | Always picking the single most likely token; no randomness |
| **Long tail** | The huge number of unlikely tokens whose tiny chances together add up to a lot |
| **Autoregressive** | Writing one token at a time, each based on everything before it |
| **Prefill / decode** | Reading the whole prompt at once / writing the answer token by token |
| **KV cache** | Notes the model saves about tokens it has already read, so it does not re-read them |
| **TTFT** | Time to first token: how long until the answer starts appearing |
| **Context window** | The most tokens the model can handle at once, prompt and answer together |
| **Hallucination** | An answer that sounds right but is false |
| **Agent** | An LLM that can use tools, such as running a database query, to get real information |

## Common mistakes

- Counting words or characters when the limit is in tokens.
- Sending a chat model plain text without its chat template, then wondering why it does not answer like an assistant.
- Using a high temperature for tasks with one right answer (SQL, JSON, sorting things into categories).
- Setting both top-k and top-p without knowing that both filters apply.
- Expecting temperature 0 to give exactly the same output every single time on a GPU server.

## Read more

- Andrej Karpathy, *Let's build the GPT Tokenizer* (YouTube video): builds BPE from scratch, step by step.
- [Tiktokenizer](https://tiktokenizer.vercel.app): type any text and see how different models cut it into tokens.
- Hugging Face blog, [*How to generate text*](https://huggingface.co/blog/how-to-generate): greedy, top-k and top-p, with examples.
- Hugging Face Transformers docs, *Chat templates*.
