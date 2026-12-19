# Quiz after: Iteration 001

These questions are about what you just ran and saw. Write down all 10 answers first, then check them in the Answers section at the end.

Reminder: a **token** is a small piece of text the model reads and writes as one unit; the **tokenizer** cuts text into tokens; a **logit** is the model's raw score for one possible next token.

### 1. "The data warehouse is ready." was 6 tokens; the same sentence in Arabic, with fewer characters, was 8. Why?

- A. Arabic is written right to left
- B. The tokenizer has fewer long Arabic pieces in its vocabulary, so it splits Arabic into smaller parts
- C. The Arabic sentence has more words
- D. Arabic needs a different model

### 2. The date "2026-12-19 12:27:33" became 19 tokens, one per character. Why did Qwen's designers split digits one by one?

- A. To save memory
- B. So numbers are always split the same way, which helps the model with arithmetic
- C. Because dates are rare in training data
- D. It is a bug

### 3. The model returned 151,936 scores (logits, one for each possible next token), but the tokenizer has 151,669 tokens. Why the difference?

- A. The model has a different tokenizer
- B. Some tokens were deleted after training
- C. The output layer is padded to a round size that GPUs handle efficiently; the extra rows are never used
- D. The extra scores are for special tokens only

### 4. At temperature 0.2, " SQL" had 84.8% probability. At temperature 2.0 it had 0.7%. What happened?

- A. The model changed its mind
- B. Dividing the logits by 2.0 shrank the gaps between scores, so probability spread out over the whole vocabulary
- C. Temperature 2.0 removed " SQL" from the vocabulary
- D. The script has a bug

### 5. Greedy decoding gave the same text in all three runs. Why?

- A. The random seed was fixed
- B. Greedy always picks the most likely token, so there is no randomness
- C. The output was cached
- D. Three runs are too few to see a difference

### 6. At temperature 1.5 with no top-p, the model wrote nonsense in random languages. What would fix it most directly?

- A. A longer prompt
- B. More GPUs
- C. Top-p (e.g. 0.9) or top-k, to cut off the long tail of unlikely tokens
- D. A bigger max_new_tokens

### 7. With `enable_thinking=False` (the setting that switches off Qwen3's written reasoning), the chat template (the recipe that turns messages into one prompt text) ends with an empty `<think></think>`. What is it for?

- A. It is a formatting mistake
- B. It fills in the reasoning section as empty, so the model goes straight to the answer
- C. It tells the model to think silently
- D. It marks the end of the conversation

### 8. In `next_token.py` the prompt (the text we send to the model) has no chat template, and one sample continued "True or False?". Why?

- A. The model was confused by the temperature
- B. Without the chat template there is no assistant turn, so the model just continues the text like a document
- C. The model always asks questions back
- D. top-p was too high

### 9. The most likely next token was " SQL", which is a language, not a database. What does this show?

- A. The model is broken
- B. The model predicts likely text, not checked facts, which is where hallucinations come from
- C. SQL is a database
- D. Temperature was too low

### 10. Why did `explore_tokens.py` not need a GPU (graphics card, the chip that runs the model)?

- A. It used a small model
- B. Tokenization is a fast text algorithm, not a neural network
- C. It ran on the GPU automatically
- D. The tokenizer was cached

---

## Answers

Check these only after you have answered every question.

**1. B.** The tokenizer's dictionary was learned from text that was mostly English. So it contains many long English pieces (` warehouse` is a single token), but fewer long Arabic pieces. Arabic words therefore get cut into smaller parts, and the same sentence becomes more tokens even though it has fewer characters. In practice, that means Arabic-speaking users pay more, wait longer and fit less text, which is worth knowing if your users write in Arabic.
*Why not the others:* A: the direction of writing does not matter to the tokenizer; it just reads bytes in order. C: the number of tokens depends on how the words are cut, not mainly on how many words there are. D: the same model handles both; it just needs more tokens for Arabic.

**2. B.** Imagine the dictionary had "2026" as one token but had to split "2027" into "20" + "27". Then two almost identical numbers would look completely different to the model, and learning maths like "2026 + 1" would be much harder. When every digit is its own token, every number is built the same way, from the same 10 pieces, so the model can learn the rules of numbers more easily. The cost is more tokens: the date became 19 tokens, one per character.
*Why not the others:* A: it actually uses *more* tokens, so it does not save anything. C: dates are very common in training text. D: it was a deliberate design choice, also used in Llama 3.

**3. C.** GPUs calculate fastest when the sizes of the tables of numbers they work with are "round" in computer terms, like multiples of 64 or 128. 151,669 is not round, so the designers made the output layer 151,936 = 128 × 1,187. The extra 267 slots are like spare compartments in a box: they exist, but no token ever lives there. During training the model learned to give them very low scores, so they are never picked.
*Why not the others:* A: the model and tokenizer come as a pair from the same files. B: nothing was deleted; the extra slots were never used. D: special tokens are inside the 151,669 dictionary entries already.

**4. B.** The model's scores were exactly the same in both runs; it did not change its mind. Temperature only divides all scores by the same number before softmax. Dividing by 0.2 made the gaps between scores 5 times bigger, so ` SQL` stood far above the rest (84.8%). Dividing by 2.0 halved the gaps, so the scores became close to each other, and the chances spread out over all 150,000 tokens; even the favourite got only 0.7%. Note that ` SQL` stayed the most likely token at every temperature: temperature never changes the order, only how spread out the chances are.
*Why not the others:* A: the model's scores do not depend on the temperature at all. C: temperature never removes tokens; that is what top-k and top-p do. D: this is exactly what temperature is supposed to do.

**5. B.** Greedy decoding has no dice roll: at every step it simply takes the token with the highest score. The same text always gives the same scores, so the same token wins every time, and the whole answer comes out the same. (Small caveat: on a busy GPU server, tiny rounding differences in the maths, for example when many users' requests are processed together, can very rarely change which token is on top.)
*Why not the others:* A: a seed only matters when there is randomness; greedy has none. C: nothing was cached between runs. D: you could run greedy a thousand times and get the same text.

**6. C.** Out of 150,000 tokens, almost all are wrong in any given spot: Chinese characters, code symbols, random word pieces. Each has a tiny chance, but there are so many of them that together they can add up to most of the total. This crowd is called the long tail. A high temperature makes the tail even bigger, so the random pick often lands on nonsense. Once one nonsense token is in the text, the next guesses build on it and everything goes off the rails. Top-p (keep only tokens that add up to 90%) or top-k (keep only the top 20–50) throws the tail away before the pick, so only sensible tokens remain.
*Why not the others:* A: a longer prompt does not change how the token is picked. B: more GPUs make it faster, not smarter. D: more tokens would only mean more nonsense.

**7. B.** Qwen3 normally writes its reasoning first, between `<think>` and `</think>`, and then the answer. It learned that the answer always comes right after `</think>`. When we put an empty `<think></think>` at the end of the prompt ourselves, it looks to the model as if the thinking is already done, so it goes straight to the answer. Writing the beginning of the model's reply yourself like this is called prefilling, and it is a common trick to steer what the model writes.
*Why not the others:* A: the template adds it on purpose. C: the model does not think at all here; there is no hidden thinking. D: the end of a message is marked by `<|im_end|>`, not by think tags.

**8. B.** A chat model only behaves like an assistant inside its chat format, where it sees `<|im_start|>assistant` and knows it should answer. `next_token.py` sent plain text with no template, so there was no "assistant" turn. The model did what it learned first: continue the text as if it were part of some document. "The most popular database for analytics is" looks like the start of a quiz question in a textbook, so it continued with "True or False?".
*Why not the others:* A: temperature changes how random the pick is, not what kind of text the model thinks it is writing. C: inside the chat format, the model answers normally. D: top-p only cuts off unlikely tokens; "True or False?" was a likely continuation for a quiz-like text.

**9. B.** SQL is a language for asking databases questions, not a database. (Databases are things like PostgreSQL or Oracle.) The model still put " SQL" on top, because in the text it learned from, "SQL" very often appears in sentences about databases and analytics. The model predicts what *sounds* likely, not what is *checked* to be true. An answer that sounds right but is false is called a hallucination. That is why our agent will look up real data with tools instead of trusting the model's memory.
*Why not the others:* A: the model did exactly what it was built to do: predict likely text. C: SQL is a language, not a database. D: at a low temperature " SQL" would be picked even more often; temperature cannot make a wrong favourite right.

**10. B.** A tokenizer does not do heavy maths. It looks up pieces of text in its dictionary and applies its merge rules, the same kind of simple text work your computer does when you press Ctrl+F. The computer's main processor (CPU) does this in a blink. A GPU is only needed for the model itself, which does billions of multiplications for every token.
*Why not the others:* A: no model was loaded in that script, only the tokenizer. C: nothing was moved to the GPU. D: caching only saves downloading the files; the tokenizer would not need a GPU even the first time.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress) next to your quiz-before score.
