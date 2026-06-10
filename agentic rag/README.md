# Agentic RAG Homework

This folder contains the `agentic_rag_homework.py` script and `.env` template for the LLM Zoomcamp Module 1 homework.

## Project structure

- `agentic_rag_homework.py`: Python script that performs the six homework steps.
- `.env`: Environment file holding the `GROQ_API_KEY`.
- `README.md`: This explanation document.

## What the script does

### Imports and setup

- `dotenv.load_dotenv`: loads local environment variables from `.env`.
- `gitsource.GithubRepositoryDataReader`: downloads files from GitHub at a specific commit.
- `gitsource.chunk_documents`: splits documents into chunks for RAG.
- `minsearch.Index`: builds a local search index over text content.
- `groq.Groq`: creates requests to the Groq API.
- `toyaikit.tools.Tools`: formats tool function metadata for tool-enabled chat.

### Q1: Fetch lesson files from GitHub

- Loads the repository `DataTalksClub/llm-zoomcamp` at commit `8c1834d`.
- Reads markdown files and filters only files under any `/lessons/` folder.
- Prints the number of lesson pages found.

**Result**: `72` lesson markdown documents.

### Q2: Build search index and run a query

- Builds a `minsearch.Index` with `content` as a text field and `filename` as a keyword field.
- Searches for a specific question about the agentic loop.
- Prints the filename of the top matching lesson file.

**Result**: `01-agentic-rag/lessons/14-agentic-loop.md`

### Q3: RAG function with Groq

- Creates a simple retrieval-augmented generation function.
- Uses the index search results to build a context string.
- Sends a prompt to Groq via `chat.completions.create`.
- Returns the answer and the prompt token count.

**Result**: `5728` prompt tokens for the query.

### Q4: Chunking

- Uses `chunk_documents(documents, size=2000, step=1000)`.
- Prints the number of resulting chunks.

**Result**: `295` chunks.

### Q5: Re-index with chunks and compare

- Builds a new index from the chunked documents.
- Runs the same RAG query again.
- Prints the new prompt token count and compares it to Q3.

**Result**: `1455` prompt tokens after chunking, which is about `3x fewer`.

### Q6: Build a search agent with tools

- Creates a `lesson_search` tool using `toyaikit.tools.Tools`.
- Creates a chat prompt that asks the model to perform multiple searches before answering.
- Runs the query and counts how many search tool calls were made.

**Result**: search was called `4` times.

## Why this matters

- Q1 verifies that the dataset is loaded correctly from GitHub.
- Q2 tests indexing and retrieval accuracy.
- Q3 measures the cost impact of adding retrieved context to the prompt.
- Q4 shows how chunking changes the structure of the data.
- Q5 compares token usage before and after chunking.
- Q6 demonstrates an agentic workflow where the model uses tools to gather evidence before answering.

## How to run

1. Install dependencies:

```bash
python -m pip install gitsource minsearch groq toyaikit python-dotenv
```

2. Fill in `.env` with your Groq API key:

```env
GROQ_API_KEY=your_key_here
```

3. Run the script:

```bash
python "agentic rag\agentic_rag_homework.py"
```

## Notes

- `agentic_rag_homework.py` reads `.env` from the same folder.
- `.env` is ignored by git in the root `.gitignore` to protect credentials.
- The model used is `llama-3.1-8b-instant`, which is supported by Groq.
