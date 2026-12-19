"""Load a local LLM onto one GPU and ask it a question.

Run:  CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py

What the script does:
    1. Loads the tokenizer and the model from disk into the GPU's memory.
    2. Writes the question in the chat format that the model was trained on.
    3. Lets the model write an answer, and measures how fast it writes.

Words used below:
    LLM        large language model: a program that learned, from a huge amount of text,
               to guess the next piece of text
    token      a small piece of text (a word or a part of one) that the model reads and
               writes as one unit
    tokenizer  the program that cuts text into tokens and turns them into numbers, and back
    weights    the billions of numbers that the model learned; together they are the model
    prompt     everything we send to the model
    GPU        graphics card: the chip that does the model's calculations
"""

import time
from pathlib import Path

import torch

# transformers is the standard Python package for loading and running language models.
# Its two "Auto" classes look into the model's folder and pick the right code for that model.
from transformers import AutoModelForCausalLM, AutoTokenizer

# Where the model's files are: the folder models/Qwen3-8B inside your home folder.
MODEL_PATH = Path.home() / "models" / "Qwen3-8B"
QUESTION = "In two sentences: what is the difference between a data warehouse and a data lake?"


def main() -> None:
    # --- 1. Load the tokenizer and the model --------------------------------------------------
    start = time.perf_counter()  # start a stopwatch, to see how long loading takes
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    # from_pretrained() reads the weights from disk. "Causal LM" is the technical name for a
    # model that writes text from left to right, one token after another.
    #   dtype=torch.float16  keep every weight as an fp16 number (2 bytes)
    #   device_map="cuda"    put the weights straight into the GPU's memory
    # The weights are stored in bf16, but V100 has no bf16 support, so we load them as fp16.
    # (bf16 is another 2-byte number format.)
    model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, dtype=torch.float16, device_map="cuda")
    # memory_allocated() is in bytes. Dividing by 1024**3 turns bytes into GiB.
    print(
        f"Loaded in {time.perf_counter() - start:.1f}s, "
        f"GPU memory used: {torch.cuda.memory_allocated() / 1024**3:.1f} GiB"
    )

    # --- 2. Write the question in the model's chat format ---------------------------------------
    # A conversation is a list of messages. Each message says who speaks ("role") and what
    # they say ("content"). Here there is one message, from the user.
    messages = [{"role": "user", "content": QUESTION}]
    # A chat model expects its own chat format; the tokenizer knows how to build it.
    # apply_chat_template() turns the messages into one piece of text with the special
    # markers that the model was trained on.
    #   tokenize=False              give back text, not token numbers
    #   add_generation_prompt=True  end with the marker "now the assistant speaks", so that the
    #                               model answers and does not continue the user's message
    #   enable_thinking=False       Qwen3 can write out its reasoning before the answer;
    #                               this switches that off, for a short and fast answer
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    # tokenizer(prompt) cuts the text into tokens and gives back their numbers.
    #   return_tensors="pt"  as a PyTorch tensor (PyTorch's word for a block of numbers)
    #   .to("cuda")          copy the numbers to the GPU, because that is where the model is
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    # input_ids is a table with one row for each text and one column for each token.
    # shape[1] is the number of columns: the number of tokens in our prompt.
    print(f"Prompt is {inputs.input_ids.shape[1]} tokens")

    # --- 3. Generate the answer -----------------------------------------------------------------
    start = time.perf_counter()
    # generate() writes the answer, one token at a time.
    #   **inputs            pass on everything the tokenizer gave us
    #   max_new_tokens=200  stop after 200 new tokens at the latest
    #   do_sample=False     always take the most likely next token ("greedy decoding"),
    #                       so the same question always gets the same answer
    output = model.generate(**inputs, max_new_tokens=200, do_sample=False)
    seconds = time.perf_counter() - start

    # The output is the prompt followed by the answer. output[0] is the first (and only) text.
    # [number of prompt tokens :] cuts the prompt off the front and keeps the new tokens.
    new_tokens = output[0][inputs.input_ids.shape[1] :]
    # decode() turns token numbers back into text. skip_special_tokens=True leaves out the
    # markers, for example the one that says "the answer ends here".
    print("\n" + tokenizer.decode(new_tokens, skip_special_tokens=True) + "\n")
    # Speed = number of new tokens ÷ seconds.
    print(f"{len(new_tokens)} tokens in {seconds:.1f}s = {len(new_tokens) / seconds:.1f} tokens/s")


# Run main() when this file is started as a program, but not when another file imports it.
if __name__ == "__main__":
    main()
