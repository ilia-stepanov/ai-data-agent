# Quiz before: Iteration 001

Answer from what you know now. Write down all 10 answers first, then check them in the Answers section at the end. Guessing is fine.

A few words used below: an **LLM** (large language model) is a program that learned from lots of text to guess what comes next, like ChatGPT. A **token** is a small piece of text (a word, part of a word, a digit) that the model reads and writes as one unit. A **tokenizer** is the program that cuts text into tokens and turns them into numbers.

### 1. What does BPE (byte-pair encoding) do when building a tokenizer's dictionary of tokens?

- A. Translates all text into English first
- B. Starts from single characters or bytes and repeatedly merges the most frequent pair into a new token
- C. Splits text on spaces only
- D. Compresses the model's weights (the numbers it learned in training)

### 2. What are logits?

- A. The model's raw scores for each possible next token, before they become probabilities
- B. The log files the model writes
- C. The input token IDs
- D. The model's weights in log scale

### 3. What does softmax do?

- A. Picks the token with the highest score
- B. Removes negative scores
- C. Turns any list of scores into probabilities that are positive and add up to 1
- D. Sorts the tokens alphabetically

### 4. Temperature is a setting used when the model picks its next token. Lowering it (e.g. from 1.0 to 0.2) makes the output:

- A. More random
- B. More predictable: the most likely tokens become even more likely
- C. Longer
- D. Faster to generate

### 5. What does top-p = 0.9 mean?

- A. Pick from the 90 most likely tokens
- B. Pick only tokens with a probability above 90%
- C. Pick from the smallest set of most likely tokens whose probabilities add up to 90%
- D. Generate 90% of the requested tokens

### 6. "Autoregressive" generation means:

- A. The model trains itself while it generates
- B. Each new token is predicted from the prompt plus all tokens generated so far, one at a time
- C. The model generates all tokens at the same time
- D. The model repeats the prompt back

### 7. Why do LLMs often fail to count the letters in a word like "strawberry"?

- A. They cannot count at all
- B. They see tokens (pieces like "str", "aw", "berry"), not individual letters
- C. The word is not in their training data
- D. Temperature is too high

### 8. The same sentence in English and in Arabic is usually:

- A. The same number of tokens
- B. More tokens in Arabic, because most tokenizers learned mainly from English text
- C. More tokens in English, because English words are longer
- D. Impossible to compare

### 9. What is the main job of special tokens like `<|im_end|>`?

- A. Make the text look nicer
- B. Mark structure, such as where a message ends, so the model knows when to stop
- C. Encrypt the conversation
- D. Count the tokens used

### 10. A model has a context window of 32k (32,000). This means:

- A. The model can read 32,000 words
- B. The model can handle 32,000 characters
- C. The prompt plus the generated answer can be at most about 32,000 tokens
- D. The model can answer 32,000 questions

---

## Answers

Check these only after you have answered every question.

**1. B.** BPE builds the token dictionary from real text. It starts with the smallest pieces (single bytes, roughly single letters) and looks for the two pieces that most often stand side by side, for example `t` and `h`. It glues them into a new piece, `th`, adds it to the dictionary, and repeats thousands of times: `th` + `e` → `the`, ` ` + `the` → ` the`, and so on. In the end, common words like " the" or endings like "ing" are one token, and rare words stay split into several pieces.
*Why not the others:* A: no translation happens, every language is handled the same way. C: splitting on spaces would make every word its own entry, and a new word would be "unknown"; BPE avoids that. D: BPE is about text, not the model's weights.

**2. A.** Each time the model runs, it gives a score to every token in its dictionary (about 152,000 scores). That score is the logit. A higher logit means "I think this token is more likely to come next". Logits are not percentages yet: they can be negative, like -3.2, and they do not add up to 100. Softmax (question 3) turns them into percentages.
*Why not the others:* B: the name sounds like "log", but it has nothing to do with log files. C: token IDs are what goes *into* the model; logits come *out*. D: weights are what the model learned in training; logits are what it outputs for one specific text.

**3. C.** Softmax takes any list of scores and turns them into chances. Every chance becomes positive, they all add up to 1 (100%), and higher scores get much bigger chances. Example: scores 3, 2 and 1 become about 67%, 24% and 9%. The formula is P(i) = e^(score i) / (sum of e^(score) for all tokens): raise the special number e (about 2.718) to the power of each score, then divide by the total.
*Why not the others:* A: picking the top token is greedy decoding, a separate step that may come after softmax. B: negative scores are not removed, they just become small chances. D: order does not matter to softmax, and nothing is sorted alphabetically.

**4. B.** Before softmax, every score is divided by the temperature. Dividing by a small number like 0.2 is the same as multiplying by 5, so the gaps between scores get 5 times bigger, and the favourite token wins by a lot more. The output becomes more predictable. At a temperature close to 0, the favourite gets almost 100%, which is the same as always picking the top token (greedy).
*Why not the others:* A: that is what *raising* the temperature does. C: temperature does not set the length; `max_new_tokens` does. D: the maths takes the same time at any temperature.

**5. C.** Top-p (also called nucleus sampling) sorts the tokens from most to least likely and keeps adding them until their chances add up to p, here 90%. Only those tokens can be picked. Example: ` SQL` 50%, ` Postgres` 30%, ` Excel` 15%: after three tokens the total is 95%, so only these three stay in. The nice thing is that it adapts: when the model is very sure, maybe one token is kept; when it is unsure, maybe hundreds.
*Why not the others:* A: "keep the 90 most likely" would be top-k with k = 90, a different setting. B: almost no token ever has more than 90%, so usually nothing would be left. D: the answer length is set by `max_new_tokens`.

**6. B.** The model writes one token, adds it to the text, then reads everything again to guess the next token, and so on. "Auto" means self, and "regressive" here means it feeds its own output back in as input. This is why a 500-token answer takes about 10 times longer than a 50-token one: each token is a separate trip through the model.
*Why not the others:* A: the model does not learn anything while it answers; its weights stay fixed. C: that is the opposite; each token needs the one before it, so they cannot all be made at once. D: it continues after the prompt, it does not repeat it.

**7. B.** The model never sees the letters s-t-r-a-w-b-e-r-r-y. It sees three numbers, like 495, 672 and 15357, for the pieces `str`, `aw` and `berry`. To count the r's, it would need to remember how each piece is spelled, like remembering that "7" is spelled s-e-v-e-n. It often has not learned that well, so it guesses.
*Why not the others:* A: models can count things they can actually see, like words in a list. C: "strawberry" is a very common word. D: even with temperature 0 the model fails, because the problem is how it sees the word, not randomness.

**8. B.** The tokenizer's dictionary was built mostly from English text, so it has many long English pieces: a whole English word is often one token. It has fewer Arabic pieces, so an Arabic word is cut into several smaller ones. The same meaning costs more tokens: you pay more, wait longer, and fit less text into the model.
*Why not the others:* A: the counts are different, and we measured it (6 vs 8). C: it is the other way round; English is the language the dictionary knows best. D: you can simply run both through the tokenizer and count.

**9. B.** Special tokens are like punctuation for a conversation. `<|im_start|>` says "a message starts here", `<|im_end|>` says "this message is finished". The model learned to write `<|im_end|>` when its answer is done, and the program stops generating when it sees it. Without these markers, the model would not know where your question ends and its answer begins.
*Why not the others:* A: you never see them in the final answer; they are removed before display. C: they are ordinary dictionary entries, nothing is hidden. D: counting tokens is done by the program, not by special tokens.

**10. C.** The context window is the largest amount of text the model can handle at once, measured in tokens, and it counts *both* your prompt *and* the answer. If your prompt is 30,000 tokens, only about 2,000 are left for the answer. 32,000 tokens is about 24,000 English words, and fewer in languages that need more tokens per word.
*Why not the others:* A and B: the limit is in tokens, not words or characters. D: it has nothing to do with the number of questions; it is about how much text fits in one go.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress).
