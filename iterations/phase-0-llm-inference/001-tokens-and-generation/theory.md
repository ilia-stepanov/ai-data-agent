# Theory: Iteration 001

What you need to know about tokens and about how an LLM picks each word.

## 1. Tokens

A model cannot read text. It reads **token IDs**, integers that point into a fixed **vocabulary**. Qwen3's vocabulary has about 151,000 tokens.

A **tokenizer** converts text into token IDs and back:

```
"The data warehouse"  ->  ["The", " data", " warehouse"]  ->  [785, 821, 30112]
```

Rules of thumb:
- In English, 1 token ≈ ¾ of a word ≈ 4 characters.
- Everything about an LLM is counted in tokens: price, speed, context length.
- The tokenizer is an ordinary text algorithm (lookups and merge rules), not a neural network, so it runs on the CPU. Only the model needs the GPU.

**Effects you can see:**

- **Other languages cost more.** The vocabulary is learned from training text that is mostly English, so English gets long tokens (` warehouse`), while Arabic or Russian get split into short pieces. The same sentence was 6 tokens in English, 8 in Arabic and 9 in Russian: more cost, slower answers, less room in the context.
- **Models do not see letters.** "strawberry" arrives as `str | aw | berry`, three IDs. To count its r's, the model would need to have learned how each token is spelled. That is why LLMs fail such simple-looking tasks.
- **Digits are split one by one** in Qwen (and Llama 3). If "2026" were one token and "2027" two, numbers would be cut up inconsistently. One digit per token makes arithmetic more regular.
- **A leading space belongs to the next token:** ` data`, not `data` + a space token.

## 2. How a tokenizer is built: BPE

**Byte-pair encoding (BPE)** learns the vocabulary from a large text collection:

1. Start with the 256 possible bytes as tokens.
2. Find the pair of tokens that appears next to each other most often (e.g. `t` + `h`).
3. Merge it into a new token (`th`) and repeat until the vocabulary reaches its target size.

Frequent words become one token; rare words stay split into pieces. Because it starts from bytes, any text can be encoded: there are no "unknown" words.

**Vocabulary size vs output size.** The model's output layer can be slightly bigger than the vocabulary: Qwen3 returns 151,936 scores but its tokenizer has 151,669 tokens. Matrix sizes that are multiples of 64 or 128 run faster on GPUs (151,936 = 128 × 1,187), so the layer is padded. The extra slots are never used, and the model learns to give them very low scores.

**Trade-off of vocabulary size:**

| Bigger vocabulary | Smaller vocabulary |
|---|---|
| Fewer tokens per text: cheaper, faster, more fits in context | More tokens per text |
| Bigger embedding and output layers | Smaller model layers |
| Rare tokens get less training | Each token is well trained |

Other algorithms you may hear about: **WordPiece** (BERT) and **SentencePiece/Unigram** (T5, Llama 2).

## 3. Special tokens and chat templates

**Special tokens** are reserved IDs that mark structure, not text: `<|im_start|>`, `<|im_end|>`, `<|endoftext|>`.

A **chat template** formats a list of messages into one string using those tokens:

```
<|im_start|>system
You are a SQL expert.<|im_end|>
<|im_start|>user
How many trips are there?<|im_end|>
<|im_start|>assistant
```

- Each model family has its own template, and using the wrong one makes answers worse.
- Generation stops when the model outputs its **end-of-turn** token.
- A **system prompt** is simply the first message, with the role `system`.
- **Base model vs instruct (chat) model:** a base model only continues text; an instruct model was further trained to follow the chat format and act as an assistant. Even an instruct model behaves like a text continuer when you send raw text without the template: given "The most popular database for analytics is", it may continue with "True or False?" as if it were writing a quiz document.
- **`add_generation_prompt=True`** ends the prompt with `<|im_start|>assistant`, so the next thing the model writes is the answer.
- **Thinking mode.** Qwen3 can write its reasoning inside `<think>...</think>` first. With `enable_thinking=False`, the template adds an *empty* `<think>\n\n</think>` to the prompt. The model learned that the answer comes after `</think>`, so it skips the reasoning. Writing the start of the model's reply yourself like this is called **prefilling**, a common trick for steering output.

## 4. From logits to the next token

One forward pass of the model returns a **logit** (raw score) for every token in the vocabulary. Then:

```
logits ─► ÷ temperature ─► softmax ─► probabilities ─► top-k / top-p filter ─► pick one token
```

**Softmax** turns scores into probabilities that add up to 1:

```
P(token i) = e^(logit_i / T) / Σ e^(logit_j / T)
```

| Setting | What it does | Typical value |
|---|---|---|
| **Temperature (T)** | T < 1 sharpens the distribution, T > 1 flattens it | 0 for SQL and extraction; 0.7–1.0 for writing |
| **Top-k** | Keep only the k most likely tokens | 20–50 |
| **Top-p (nucleus)** | Keep the smallest set of tokens whose probabilities add up to p | 0.9–0.95 |
| **Greedy** (`do_sample=False`) | Always take the most likely token | Deterministic tasks |
| **Max new tokens** | Hard limit on the answer length | Depends on the task |
| **Repetition penalty** | Lowers the scores of tokens already used | 1.0–1.2 |

**What temperature does and does not change.** Dividing by T never changes the *order* of tokens, only how spread out the probabilities are. Measured on Qwen3-8B for *"The most popular database for analytics is"*:

| Next token | T = 0.2 | T = 1.0 | T = 2.0 |
|---|---|---|---|
| ` SQL` | 84.8% | 9.9% | 0.7% |
| ` Oracle` | 4.0% | 5.4% | 0.5% |

**The long tail.** Of 150,000 tokens, almost all are wrong in any given place. Each has a tiny probability, but together they can hold most of it, especially at high temperature. Sampling from the full distribution then often picks a nonsense token, and once one is picked the text goes off the rails. **Top-p and top-k cut off the tail**, which is why a high temperature without them produced random words in random languages.

**Greedy is deterministic** because there is no randomness to vary. (On GPUs, tiny floating-point differences, for example from batching with other requests, can still very rarely change a result.)

## 5. Autoregressive generation

The model writes **one token at a time**, and each new token becomes part of the input for the next:

```
prompt                         -> " SQL"
prompt + " SQL"                -> ","
prompt + " SQL,"               -> " but"
...until the end-of-turn token or the max_new_tokens limit
```

- **Prefill:** process the whole prompt at once. This is fast and parallel, and it fills the KV cache.
- **Decode:** generate token by token. This is slow and sequential, limited by memory bandwidth (Iteration 000).
- **Time to first token (TTFT)** is mostly prefill; **tokens per second** is decode speed.

## 6. Why this matters for an agent

- **Hallucination:** the model picks *likely* tokens, not *true* ones. Agents fight this by giving the model real data through tools.
- **Deterministic steps** such as writing SQL or calling a tool use temperature 0.
- **Context budget:** the system prompt, tool descriptions, history and retrieved documents all share one token limit.

**Context window:** the maximum number of tokens the model can handle, counting the prompt *and* the generated answer together. A 32k window does not mean 32,000 words: how many words fit depends on the language and the text.

## Key terms

| Term | Meaning |
|---|---|
| **Token** | Unit of text the model reads and writes, with an ID in the vocabulary |
| **Vocabulary** | The fixed set of all tokens a model knows |
| **Tokenizer** | Converts text to token IDs and back |
| **BPE** | Byte-pair encoding: builds a vocabulary by repeatedly merging frequent pairs |
| **Special token** | Reserved token that marks structure, like the end of a message |
| **Chat template** | The model's format for turning messages into one prompt string |
| **Base / instruct model** | Text continuer / model trained to follow instructions in chat format |
| **Context window** | Maximum tokens of input plus output the model can handle |
| **Logit** | Raw score the model gives each possible next token |
| **Softmax** | Function that turns scores into probabilities summing to 1 |
| **Temperature** | Divides logits to make output more or less random |
| **Top-k / top-p** | Keep only the k most likely tokens / the most likely tokens covering probability p |
| **Greedy decoding** | Always choosing the most likely token |
| **Autoregressive** | Generating one token at a time, each based on all earlier ones |
| **Prefill / decode** | Processing the prompt / generating new tokens |
| **TTFT** | Time to first token |
| **Prefilling** | Writing the start of the model's reply yourself to steer it |
| **Long tail** | The many unlikely tokens that together hold much of the probability |
| **Hallucination** | A fluent but false answer |

## Common mistakes

- Counting words or characters when the limit is in tokens.
- Sending a chat model raw text without its chat template.
- Using a high temperature for tasks with one right answer (SQL, JSON, classification).
- Setting both top-k and top-p without knowing that both filters apply.
- Assuming temperature 0 is always perfectly reproducible on GPUs.

## Read more

- Andrej Karpathy, *Let's build the GPT Tokenizer* (YouTube video): builds BPE from scratch.
- [Tiktokenizer](https://tiktokenizer.vercel.app): type text and see how different models tokenize it.
- Hugging Face blog, [*How to generate text*](https://huggingface.co/blog/how-to-generate): greedy, beam search, top-k and top-p, with examples.
- Hugging Face Transformers docs, *Chat templates*.
