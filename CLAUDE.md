# Instructions for AI agents working on this repo

This repo is a self-study course: the owner learns AI engineering and data engineering for interviews by building a data agent in 30-minute iterations. Read [iterations/README.md](iterations/README.md) for how an iteration works and [ROADMAP.md](ROADMAP.md) for the plan.

## Rule 1: write so a 14-year-old can follow

This is the most important rule. The first drafts were too advanced and had to be rewritten. Every learning file (`README.md`, `theory.md`, both quizzes, `interview-questions.md`) must be readable by a smart 14-year-old with no background in programming, GPUs or machine learning.

- **Define every term the first time it appears in each file**, in brackets or in the next sentence. This includes tool names and file names, not only ML words. Bad: "`uv` reads `pyproject.toml`". Good: "`uv` (a tool that installs Python and the libraries a project needs) reads `pyproject.toml` (the file that lists what the project needs)".
- Each file must make sense on its own: a term explained in `theory.md` is explained again, briefly, the first time it appears in the README and in each quiz.
- **Give a concrete example or an everyday analogy for every idea.** Numbers from what we actually ran are the best examples.
- **Explain every formula**: what each symbol means and how to read it, then work through one example with real numbers.
- Short sentences. Plain English. No unexplained abbreviations. No "simply", "obviously", "just".
- Do not remove facts to make things simpler: explain them instead.

## Rule 2: the files of an iteration

Each iteration lives in `iterations/phase-N-name/NNN-name/` and has:

- **`quiz-before.md` and `quiz-after.md`**: 10 questions each, options A–D. All questions first, then one `## Answers` section at the end. Never put an answer right after its question. Each answer has a plain-language explanation of why it is right, with an example, and a short *Why not the others:* line for the wrong options. Questions also define terms in brackets, as long as that does not give the answer away.
- **`theory.md`**: concepts, examples, formulas, common mistakes, read-more, and a `## Key terms` table with rows like `| **Term** | meaning |` (the glossary script reads that format). It must contain everything needed to answer every question in both quizzes: check each question against it.
- **`README.md`**: the build steps, timed (quiz 5 / theory 5 / build 10 / quiz 5 / interview 5 minutes). Say what each command does and what each new tool or file is.
- **`interview-questions.md`**: questions first, model answers at the end.

After changing any `theory.md`, run `uv run python scripts/build_glossary.py` to regenerate [docs/glossary.md](docs/glossary.md).

## Rule 3: git

The owner commits and pushes. Do not commit. Prepare a new iteration outside the repo until the current one is committed, so `git add -A` does not pick up unfinished work.

## Hardware

DGX-1 server: 8× Tesla V100 32 GB (no bf16: use fp16). PyTorch comes from the CUDA 12.6 (`cu126`) index, see [docs/decisions/0001-pytorch-cuda-12-6-for-v100.md](docs/decisions/0001-pytorch-cuda-12-6-for-v100.md). The model is at `~/models/Qwen3-8B`. The owner runs on GPU 0; test on GPU 1 or higher.
