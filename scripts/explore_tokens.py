"""See how the tokenizer splits text into tokens, and what a chat prompt really looks like.

Run:  uv run python scripts/explore_tokens.py
No GPU needed: the tokenizer runs on the CPU (the computer's main processor).

What the script does:
    1. Cuts a few sample texts into tokens and prints the pieces.
    2. Prints the exact text that a chat model receives for a short conversation.

Words used below:
    token       a small piece of text (a word, a part of a word, a digit) that the model
                reads and writes as one unit
    token ID    the number that stands for a token; the model only ever sees these numbers
    tokenizer   the program that cuts text into tokens and turns them into IDs, and back
    vocabulary  the tokenizer's fixed list of all the tokens it knows
"""

from pathlib import Path

# transformers is the standard Python package for loading and running language models.
# AutoTokenizer loads the tokenizer that belongs to a model.
from transformers import AutoTokenizer

# Where the model's files are: the folder models/Qwen3-8B inside your home folder.
MODEL_PATH = Path.home() / "models" / "Qwen3-8B"

# The texts to cut into tokens. Add a line of your own here and run the script again.
SAMPLES = [
    "The data warehouse is ready.",
    "مستودع البيانات جاهز.",  # Arabic: "The data warehouse is ready."
    "Хранилище данных готово.",  # Russian: the same sentence
    "SELECT avg(tip) FROM trips;",
    "strawberry",
    "2026-12-19 12:27:33",
]


def main() -> None:
    # Load only the tokenizer: a few small files and no model weights, so it takes a moment.
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    # len(tokenizer) is the size of the vocabulary.
    # The ":," prints a big number with commas between the thousands, like 150,000.
    print(f"Vocabulary size: {len(tokenizer):,} tokens\n")

    # --- 1. Cut each sample into tokens -------------------------------------------------------
    for text in SAMPLES:
        ids = tokenizer.encode(text)  # text -> a list of token IDs (whole numbers)
        # decode() goes the other way: IDs -> text. Decoding the IDs one at a time shows
        # which piece of the text each ID stands for.
        pieces = [tokenizer.decode([i]) for i in ids]
        # Print the number of characters, the number of tokens, and the pieces with " | "
        # between them. ":3" and ":2" pad the numbers with spaces, so that the lines are aligned.
        print(f"{len(text):3} chars -> {len(ids):2} tokens  {' | '.join(pieces)}")
        # The same tokens as the model sees them: only numbers. {'':20} prints 20 spaces.
        print(f"{'':20}ids: {ids}")

    # --- 2. What a chat prompt really looks like ------------------------------------------------
    # A chat model never sees "messages". It sees one long string with special tokens.
    # Each message says who speaks ("role") and what they say ("content"):
    #   system  background instructions from the developer
    #   user    the person's question
    messages = [
        {"role": "system", "content": "You are a SQL expert."},
        {"role": "user", "content": "How many trips are there?"},
    ]
    # apply_chat_template() writes the messages in the format that the model was trained on.
    #   tokenize=False              give back text, so that we can read it
    #   add_generation_prompt=True  end with the marker "now the assistant speaks"
    #   enable_thinking=False       tell Qwen3 not to write out its reasoning before the answer
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    print("\nWhat the model actually receives:\n")
    print(prompt)
    # Count the tokens of the whole prompt, markers included.
    print(f"({len(tokenizer.encode(prompt))} tokens)")


# Run main() when this file is started as a program, but not when another file imports it.
if __name__ == "__main__":
    main()
