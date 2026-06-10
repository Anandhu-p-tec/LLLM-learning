# Agentic RAG Homework - Complete Code Explanation

This document provides a line-by-line explanation of the `agentic_rag_homework.py` script, covering the meaning, workings, input/output, state transformations, data flow, and relevance of every code block.

---

## Table of Contents

1. [Imports and Setup](#imports-and-setup)
2. [Configuration](#configuration)
3. [Helper Functions](#helper-functions)
4. [Core Functions](#core-functions)
5. [Main Execution Flow](#main-execution-flow)
6. [Data Flow Diagram](#data-flow-diagram)
7. [Homework Questions Mapping](#homework-questions-mapping)

---

## Imports and Setup

### Lines 1-9: Import Statements

```python
import os
from typing import Any, Dict, List

import json
from dotenv import load_dotenv
from gitsource import GithubRepositoryDataReader, chunk_documents
from groq import Groq
from minsearch import Index
from toyaikit.tools import Tools
```

**What it does:**
- Imports required modules for environment management, type hints, JSON processing, GitHub data retrieval, Groq API interaction, and search indexing.

**Meaning:**
- `os`: Access environment variables and file paths
- `typing`: Provide type hints for function parameters and returns (improves code clarity)
- `json`: Serialize/deserialize tool outputs for API communication
- `dotenv.load_dotenv`: Load API keys from `.env` file securely
- `gitsource`: Download and parse files from GitHub repositories
- `groq.Groq`: Initialize Groq LLM client for chat completions
- `minsearch.Index`: Build local text search index using TF-IDF
- `toyaikit.tools.Tools`: Format functions as callable tools for LLM agents

**Input:** None (these are library imports)

**Output:** Modules are now available for use in the script

**Relevance:** These libraries are essential for the homework:
- GitHub data retrieval (Q1)
- Search indexing (Q2)
- LLM calls (Q3, Q5, Q6)
- Chunking and tool management (Q4, Q6)

---

### Lines 11-12: Base Directory and Environment Loading

```python
BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, ".env"))
```

**What it does:**
- Gets the folder where the script is located
- Loads environment variables from `.env` file in that same folder

**Meaning:**
- `os.path.dirname(__file__)`: Returns the absolute path to the folder containing this script
- `load_dotenv()`: Reads key=value pairs from `.env` and sets them as environment variables

**Input:** 
- `.env` file (text file with `GROQ_API_KEY=your_key_here`)

**Output:** 
- Environment variables are now accessible via `os.getenv()`

**State Transformation:**
- Before: `.env` file contains plain text secrets
- After: Secrets are in memory as environment variables

**Importance:** 
- Enables secure credential management without hardcoding API keys in the script
- Follows best practice: `.env` is added to `.gitignore` so secrets are never committed to git

---

### Lines 14-17: API Key Validation

```python
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY is not set in the environment or .env file")
```

**What it does:**
- Retrieves the Groq API key from environment variables
- Checks if it exists; if not, raises an error

**Meaning:**
- `os.getenv()`: Retrieves a previously set environment variable
- Early error check: Fail fast if configuration is missing, rather than failing later during API calls

**Input:** 
- Environment variable `GROQ_API_KEY` (set by `load_dotenv()`)

**Output:** 
- `GROQ_API_KEY` variable holds the API key string

**Data Transformation:**
- Before: API key is in environment
- After: API key is assigned to a Python variable

**Relevance:** 
- Ensures the script cannot run without proper credentials
- Prevents confusing errors later when trying to call the Groq API

---

### Lines 19-20: Model Configuration and Client Initialization

```python
MODEL_NAME = "llama-3.1-8b-instant"
groq_client = Groq(api_key=GROQ_API_KEY)
```

**What it does:**
- Defines the LLM model to use
- Creates a Groq API client with authentication

**Meaning:**
- `MODEL_NAME`: A constant string identifying the language model
- `Groq(api_key=...)`: Initializes the Groq client with the API key for authentication

**Input:** 
- `GROQ_API_KEY` from previous step

**Output:** 
- `groq_client`: A Groq client object ready to make API calls
- `MODEL_NAME`: A string constant for model identification

**State:** 
- Client is now authenticated and ready to communicate with Groq's servers

**Importance:** 
- The model choice affects cost, speed, and capability (llama-3.1-8b-instant is fast and cheap)
- Using a constant makes it easy to switch models if needed

---

## Helper Functions

### Lines 23-38: `load_lesson_documents()` - Fetches Data from GitHub

```python
def load_lesson_documents() -> List[Dict[str, str]]:
    reader = GithubRepositoryDataReader(
        repo_owner="DataTalksClub",
        repo_name="llm-zoomcamp",
        commit_id="8c1834d",
        allowed_extensions={"md"},
    )
    raw_docs = reader.read()

    documents = []
    for raw_doc in raw_docs:
        text = getattr(raw_doc, "text", None) or getattr(raw_doc, "content", None) or raw_doc.get("content", "")
        filename = getattr(raw_doc, "filename", None) or getattr(raw_doc, "path", None) or raw_doc.get("path", "")
        if filename and "/lessons/" in filename and filename.endswith(".md"):
            documents.append({"content": text, "filename": filename})

    print(f"Q1: Loaded {len(documents)} lesson markdown documents")
    return documents
```

**What it does:**
- Downloads all markdown files from a specific GitHub repository at a specific commit
- Filters to only keep files from `/lessons/` folders
- Returns a list of documents with content and filename

**Detailed Breakdown:**

**Lines 25-29: Create GitHub Reader**
```python
reader = GithubRepositoryDataReader(
    repo_owner="DataTalksClub",
    repo_name="llm-zoomcamp",
    commit_id="8c1834d",
    allowed_extensions={"md"},
)
```
- `GithubRepositoryDataReader`: Creates an object that can read files from GitHub
- Parameters:
  - `repo_owner="DataTalksClub"`: GitHub username/organization
  - `repo_name="llm-zoomcamp"`: Repository name
  - `commit_id="8c1834d"`: Specific Git commit hash (ensures reproducibility - same data every time)
  - `allowed_extensions={"md"}`: Only download markdown files

**Input:**
- GitHub repository URL and commit hash
- Network connection to GitHub

**Output:**
- `reader` object capable of downloading files

**Line 30: Download Files**
```python
raw_docs = reader.read()
```
- Executes the download
- Returns list of raw document objects from GitHub

**Input:**
- Reader object with GitHub parameters

**Output:**
- `raw_docs`: List of ~136 markdown files from the DataTalksClub/llm-zoomcamp repository

**Lines 32-38: Parse and Filter Documents**
```python
documents = []
for raw_doc in raw_docs:
    text = getattr(raw_doc, "text", None) or getattr(raw_doc, "content", None) or raw_doc.get("content", "")
    filename = getattr(raw_doc, "filename", None) or getattr(raw_doc, "path", None) or raw_doc.get("path", "")
    if filename and "/lessons/" in filename and filename.endswith(".md"):
        documents.append({"content": text, "filename": filename})

print(f"Q1: Loaded {len(documents)} lesson markdown documents")
return documents
```

**Loop Logic:**
- For each downloaded file, extract text and filename using `getattr()` (handles different object attribute names)
- Check if filename contains "/lessons/" and ends with ".md"
- If both conditions are true, add to documents list

**Data Transformation:**
- Before: Raw file objects from GitHub (~136 files)
- After: Filtered list of dictionaries with only lesson files (~72 files)

**Input:**
- `raw_docs`: ~136 markdown files from GitHub

**Output:**
- `documents`: List of 72 dictionaries, each with:
  ```python
  {
    "content": "full text of the lesson file",
    "filename": "01-agentic-rag/lessons/14-agentic-loop.md"
  }
  ```

**State:**
- Documents are now in memory, ready for indexing
- Each document has structured keys for searching

**Relevance:**
- **Answers Q1**: Shows the document loading process
- **Critical for all questions**: All subsequent steps depend on these documents
- **Importance**: Demonstrates how to work with external data sources programmatically

---

### Lines 41-47: `build_index()` - Create Search Index

```python
def build_index(documents: List[Dict[str, str]]) -> Index:
    index = Index(
        text_fields=["content"],
        keyword_fields=["filename"],
    )
    index.fit(documents)
    return index
```

**What it does:**
- Creates a searchable index over documents using TF-IDF algorithm
- Defines which fields to index and how

**Detailed Breakdown:**

**Lines 42-45: Create Index Object**
```python
index = Index(
    text_fields=["content"],
    keyword_fields=["filename"],
)
```
- Creates an empty search index
- `text_fields=["content"]`: The "content" field will be indexed using TF-IDF (full-text search)
- `keyword_fields=["filename"]`: The "filename" field will be indexed for exact matching

**Input:**
- Index type and field specifications

**Output:**
- Empty `Index` object

**Line 46: Fit the Index**
```python
index.fit(documents)
```
- Processes all documents and creates the searchable index
- Computes TF-IDF vectors for text content

**Input:**
- List of 72 documents

**Output:**
- Populated index with:
  - TF-IDF vectorizer for content field
  - Filename index for keyword matching

**Data Transformation:**
- Before: Documents are raw text
- After: Documents are converted to searchable vectors and indexed

**Line 47: Return**
```python
return index
```

**Output:**
- Fully initialized search index ready for queries

**Relevance:**
- **Answers Q2**: Shows indexing process
- **Importance**: Enables fast searching over 72 documents without scanning each one

---

### Lines 50-54: `get_first_search_filename()` - Simple Search

```python
def get_first_search_filename(index: Index, query: str) -> str:
    results = index.search(query, num_results=1)
    if not results:
        return "No results found"
    return results[0].get("filename", "Unknown")
```

**What it does:**
- Performs a search query on the index
- Returns the filename of the top result

**Input:**
- `index`: The search index created above
- `query`: Search string, e.g., "How does the agentic loop keep calling the model until it stops?"

**Line 51: Perform Search**
```python
results = index.search(query, num_results=1)
```
- Searches for the query in the index
- `num_results=1`: Return only the top 1 result
- Results are ranked by relevance (TF-IDF similarity)

**Output:**
- `results`: List containing 1 dictionary with content, filename, and relevance score

**Lines 52-54: Extract Filename**
```python
if not results:
    return "No results found"
return results[0].get("filename", "Unknown")
```
- Check if search returned any results
- If yes, extract filename from the first result

**Output:**
- Filename of the most relevant lesson for the query

**Example Output:**
```
"01-agentic-rag/lessons/14-agentic-loop.md"
```

**Relevance:**
- **Answers Q2**: Returns the filename of the top search result
- **Data Flow**: Demonstrates how search results are structured and accessed

---

### Lines 57-73: `safe_extract_response_text()` - Response Parsing

```python
def safe_extract_response_text(response: Any) -> str:
    if hasattr(response, "output_text"):
        return response.output_text
    if hasattr(response, "output") and response.output:
        first = response.output[0]
        if hasattr(first, "content") and first.content:
            first_content = first.content[0]
            return getattr(first_content, "text", "") or getattr(first_content, "plain_text", "") or str(first_content)
        return str(first)

    if hasattr(response, "choices") and response.choices:
        choice = response.choices[0]
        message = getattr(choice, "message", None)
        if message is not None:
            content = getattr(message, "content", None)
            if content:
                if isinstance(content, list):
                    text_parts = [getattr(block, "text", None) for block in content if getattr(block, "type", None) == "text"]
                    text = "".join([part for part in text_parts if part])
                    if text:
                        return text
                return str(content)
            if hasattr(message, "text") and message.text:
                return message.text
    return str(response)
```

**What it does:**
- Extracts plain text from various response formats
- Handles different API response structures robustly

**Why it's needed:**
- Different LLMs and libraries return responses in different formats
- Groq might return content in "choices[0].message.content" structure
- This function tries multiple extraction paths until one works

**Input:**
- `response`: API response object from Groq

**Output:**
- Plain text string of the answer

**Data Transformation:**
- Before: Structured response object (could be nested)
- After: Simple string with the answer text

**Logic Flow:**
1. Try direct `output_text` attribute
2. Try `output` list structure
3. Try `choices` structure (OpenAI-compatible format)
4. Fall back to string conversion

**Relevance:**
- **Critical for Q3, Q5, Q6**: All require extracting text from Groq responses
- **Robustness**: Handles multiple response formats without crashing

---

## Core Functions

### Lines 76-97: `rag_search()` - Retrieval-Augmented Generation

```python
def rag_search(index: Index, query: str, top_k: int = 3) -> Dict[str, Any]:
    results = index.search(query, num_results=top_k)
    context = "\n\n".join([result.get("content", "") for result in results if result.get("content")])

    prompt = (
        "You are a helpful assistant. Use the context below to answer the question in a concise way.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {query}\n\nAnswer:"
    )

    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        max_completion_tokens=64,
    )

    answer = safe_extract_response_text(response)
    prompt_tokens = getattr(response.usage, "prompt_tokens", None) or getattr(response.usage, "input_tokens", None)
    return {
        "answer": answer,
        "prompt_tokens": prompt_tokens,
    }
```

**What it does:**
- Implements the core RAG (Retrieval-Augmented Generation) pipeline
- Retrieves relevant documents and feeds them to the LLM
- Returns both the answer and token count

**Detailed Breakdown:**

**Line 77: Search**
```python
results = index.search(query, num_results=top_k)
```
- Searches the index for top `top_k` results (default 3)

**Input:**
- Query string: "How does the agentic loop keep calling the model until it stops?"

**Output:**
- List of 3 most relevant documents with their content and filenames

**Line 78: Build Context**
```python
context = "\n\n".join([result.get("content", "") for result in results if result.get("content")])
```
- Concatenates the content from all 3 results
- Joins them with double newlines for readability

**Data Transformation:**
- Before: 3 separate document dictionaries
- After: Single string with all relevant content

**Example context length:**
- Each lesson is ~3-8KB
- 3 lessons = ~10-20KB of text
- This is what gets sent to the LLM

**Lines 80-85: Build Prompt**
```python
prompt = (
    "You are a helpful assistant. Use the context below to answer the question in a concise way.\n\n"
    f"Context:\n{context}\n\n"
    f"Question: {query}\n\nAnswer:"
)
```
- Creates a well-structured prompt with:
  - System instruction
  - Retrieved context
  - The user's question
  - Cue for the answer

**Importance:** Well-structured prompts lead to better LLM outputs

**Lines 87-92: Call Groq API**
```python
response = groq_client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": prompt},
    ],
    max_completion_tokens=64,
)
```

**Parameters:**
- `model`: Which LLM to use
- `messages`: Conversation format with system and user messages
- `max_completion_tokens=64`: Limit output to 64 tokens (~200 words)

**Input:**
- Query + context (~1-2KB of text)

**Output:**
- Response object with:
  - Answer text
  - Token usage statistics

**Lines 94-97: Extract and Return**
```python
answer = safe_extract_response_text(response)
prompt_tokens = getattr(response.usage, "prompt_tokens", None) or getattr(response.usage, "input_tokens", None)
return {
    "answer": answer,
    "prompt_tokens": prompt_tokens,
}
```

**Output:**
- Dictionary with:
  - `answer`: The LLM's response text
  - `prompt_tokens`: Number of tokens used in the prompt

**Example Output:**
```python
{
    "answer": "The agentic loop keeps calling the model until it stops by checking if the model's output indicates it should stop...",
    "prompt_tokens": 5728
}
```

**Relevance:**
- **Answers Q3**: Shows RAG pipeline with token counting
- **Answers Q5**: Same process but with chunked documents
- **Importance**: Demonstrates how context improves LLM answers while measuring token cost

---

### Lines 100-113: `create_search_tool()` - Build Tool for Agent

```python
def create_search_tool(index: Index) -> tuple[Tools, callable, Dict[str, int]]:
    search_call_count = {"count": 0}

    def lesson_search(query: str) -> Dict[str, str]:
        """Search lesson documents by keyword and return the top matching filename snippets."""
        search_call_count["count"] += 1
        results = index.search(query, num_results=3)
        snippets = [f"{r.get('filename', 'unknown')}: {r.get('content', '')[:200]}" for r in results]
        return {"results": "\n\n".join(snippets)}

    tools = Tools()
    tools.add_tool(lesson_search)
    return tools, lesson_search, search_call_count
```

**What it does:**
- Creates a callable tool that the LLM can use
- Wraps the search function in a format compatible with Groq's tool-calling API
- Tracks how many times the tool is called

**Detailed Breakdown:**

**Line 101: Track Search Calls**
```python
search_call_count = {"count": 0}
```
- Creates a mutable dictionary to count tool invocations
- Using a dict instead of int because dicts are mutable in nested functions

**Lines 103-107: Define Search Function**
```python
def lesson_search(query: str) -> Dict[str, str]:
    """Search lesson documents by keyword and return the top matching filename snippets."""
    search_call_count["count"] += 1
    results = index.search(query, num_results=3)
    snippets = [f"{r.get('filename', 'unknown')}: {r.get('content', '')[:200]}" for r in results]
    return {"results": "\n\n".join(snippets)}
```

**Function Purpose:**
- Takes a query string
- Increments the call counter
- Searches the index
- Formats results as filename + first 200 chars of content
- Returns a dictionary with "results" key

**State Change:**
- `search_call_count["count"]` increments each time this is called

**Output Format:**
```python
{
    "results": "01-agentic-rag/lessons/14-agentic-loop.md: The agentic loop is a feedback loop where...\n\n01-agentic-rag/lessons/03-rag.md: RAG stands for Retrieval-Augmented Generation..."
}
```

**Lines 109-112: Register Tool**
```python
tools = Tools()
tools.add_tool(lesson_search)
return tools, lesson_search, search_call_count
```

- Creates a `Tools` container
- Registers the `lesson_search` function
- Returns:
  - `tools`: The tool container for API calls
  - `lesson_search`: The actual function for execution
  - `search_call_count`: Reference to track calls

**Relevance:**
- **Answers Q6**: Shows how to create agent tools
- **Importance**: Enables the LLM to use search as an action, not just receiving pre-computed context

---

### Lines 115-172: `run_agent_with_search()` - Agent Loop

```python
def run_agent_with_search(index: Index, query: str) -> Dict[str, Any]:
    tools, search_tool, search_call_count = create_search_tool(index)

    system_prompt = (
        "You're a course teaching assistant. Answer the student's question using the search tool. "
        "Make multiple searches with different keywords before answering."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query},
    ]

    tool_payloads = [{"type": "function", "function": tool} for tool in tools.get_tools()]

    while True:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            tools=tool_payloads,
            tool_choice="auto",
            max_completion_tokens=128,
        )

        choice = response.choices[0]
        message = getattr(choice, "message", None)
        tool_calls = getattr(message, "tool_calls", None) or []

        if not tool_calls:
            answer = safe_extract_response_text(response)
            return {"answer": answer, "search_calls": search_call_count["count"]}

        for tool_call in tool_calls:
            function = getattr(tool_call, "function", None)
            if function is None:
                continue
            function_name = getattr(function, "name", None)
            arguments_raw = getattr(function, "arguments", "{}")
            try:
                tool_args = json.loads(arguments_raw)
            except Exception:
                tool_args = {"query": str(arguments_raw)}

            if function_name == "lesson_search":
                tool_output = search_tool(**tool_args)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_output),
                    }
                )
            else:
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps({"results": ""}),
                    }
                )
```

**What it does:**
- Implements an agentic loop where the LLM decides when to use the search tool
- Repeatedly calls the LLM until it decides to answer (no more tool calls)
- Tracks tool usage

**Detailed Breakdown:**

**Line 116: Get Tools**
```python
tools, search_tool, search_call_count = create_search_tool(index)
```
- Creates the search tool from the previous function

**Lines 118-121: System Prompt**
```python
system_prompt = (
    "You're a course teaching assistant. Answer the student's question using the search tool. "
    "Make multiple searches with different keywords before answering."
)
```
- Instructs the LLM to act as a teaching assistant
- Encourages multiple searches before answering

**Lines 123-126: Initialize Messages**
```python
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": query},
]
```
- Conversation history
- Starts with system instruction and user question

**Data Structure:**
```python
[
    {"role": "system", "content": "You're a course teaching assistant..."},
    {"role": "user", "content": "How does the agentic loop work...?"}
]
```

**Line 128: Format Tools**
```python
tool_payloads = [{"type": "function", "function": tool} for tool in tools.get_tools()]
```
- Converts tool objects to API format
- Each tool becomes: `{"type": "function", "function": {schema}}`

**Lines 130-162: Main Loop**

**Lines 131-139: Call LLM**
```python
while True:
    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        tools=tool_payloads,
        tool_choice="auto",
        max_completion_tokens=128,
    )
```

**Parameters:**
- `tools=tool_payloads`: Available tools for the LLM
- `tool_choice="auto"`: LLM decides whether to use a tool or provide a final answer

**Output:**
- Response with either:
  - `tool_calls`: If LLM wants to use a tool
  - `content`: If LLM is providing the final answer

**Lines 141-143: Extract Response**
```python
choice = response.choices[0]
message = getattr(choice, "message", None)
tool_calls = getattr(message, "tool_calls", None) or []
```
- Gets the first choice from the response
- Extracts the message
- Gets any tool calls (empty list if none)

**Lines 145-147: Check for Tool Calls**
```python
if not tool_calls:
    answer = safe_extract_response_text(response)
    return {"answer": answer, "search_calls": search_call_count["count"]}
```
- If no tool calls, the LLM has decided to answer
- Extract and return the answer with the count of searches performed

**Lines 149-171: Process Tool Calls**
```python
for tool_call in tool_calls:
    function = getattr(tool_call, "function", None)
    if function is None:
        continue
    function_name = getattr(function, "name", None)
    arguments_raw = getattr(function, "arguments", "{}")
    try:
        tool_args = json.loads(arguments_raw)
    except Exception:
        tool_args = {"query": str(arguments_raw)}

    if function_name == "lesson_search":
        tool_output = search_tool(**tool_args)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_output),
            }
        )
    else:
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps({"results": ""}),
            }
        )
```

**For each tool call:**
1. Extract function name and arguments
2. Parse JSON arguments
3. If it's `lesson_search`, call the search function
4. Add the result to the message history
5. Continue the loop (go back to line 131 to call LLM again)

**Data Flow:**
```
LLM → "Use search tool with query: 'agentic loop'"
     ↓
Tool execution → Search results
     ↓
Add to messages: {"role": "tool", ...}
     ↓
LLM again → "Use search tool with query: 'RAG vs agents'"
     ↓
Tool execution → Search results
     ↓
Add to messages
     ↓
LLM → "Based on these searches, the answer is..." (no tool calls)
     ↓
Return answer and call count
```

**Relevance:**
- **Answers Q6**: Shows agentic loop with tool calling
- **Importance**: Demonstrates how agents iteratively gather evidence before answering

---

## Main Execution Flow

### Lines 175-213: `main()` Function

```python
def main() -> None:
    query = "How does the agentic loop keep calling the model until it stops?"
    documents = load_lesson_documents()

    index = build_index(documents)
    first_filename = get_first_search_filename(index, query)
    print(f"Q2: First search result filename: {first_filename}")

    q3_result = rag_search(index, query)
    print(f"Q3: Prompt token count: {q3_result['prompt_tokens']}")

    chunks = chunk_documents(documents, size=2000, step=1000)
    print(f"Q4: Number of chunks: {len(chunks)}")

    chunk_index = build_index(chunks)
    q5_result = rag_search(chunk_index, query)
    print(f"Q5: Prompt token count with chunked index: {q5_result['prompt_tokens']}")
    print(
        f"Q5: Token difference: {q5_result['prompt_tokens']} vs {q3_result['prompt_tokens']}"
    )

    q6_query = "How does the agentic loop work, and how is it different from plain RAG?"
    q6_result = run_agent_with_search(index, q6_query)
    print(f"Q6: Agent answer:\n{q6_result['answer']}\n")
    print(f"Q6: Search was called {q6_result['search_calls']} times")
```

**What it does:**
- Orchestrates the entire homework pipeline
- Executes Q1-Q6 in sequence
- Prints results for each question

**Execution Flow:**

**Line 176: Define Query**
```python
query = "How does the agentic loop keep calling the model until it stops?"
```
- Primary query used for Q2, Q3, Q5

**Line 177: Q1 - Load Documents**
```python
documents = load_lesson_documents()
```
- Downloads and filters 72 lesson documents from GitHub

**Output (Q1 Answer):**
```
Q1: Loaded 72 lesson markdown documents
```

**Line 179: Q2 - Build Index and Search**
```python
index = build_index(documents)
first_filename = get_first_search_filename(index, query)
print(f"Q2: First search result filename: {first_filename}")
```
- Builds search index
- Finds most relevant lesson for the query

**Output (Q2 Answer):**
```
Q2: First search result filename: 01-agentic-rag/lessons/14-agentic-loop.md
```

**Lines 182-183: Q3 - RAG with Full Documents**
```python
q3_result = rag_search(index, query)
print(f"Q3: Prompt token count: {q3_result['prompt_tokens']}")
```
- Performs RAG search
- Counts tokens used

**Output (Q3 Answer):**
```
Q3: Prompt token count: 5728
```

**Lines 185-186: Q4 - Chunking**
```python
chunks = chunk_documents(documents, size=2000, step=1000)
print(f"Q4: Number of chunks: {len(chunks)}")
```
- Splits documents into chunks (2000 chars per chunk, 1000 char overlap)
- Counts resulting chunks

**Output (Q4 Answer):**
```
Q4: Number of chunks: 295
```

**Lines 188-193: Q5 - RAG with Chunks**
```python
chunk_index = build_index(chunks)
q5_result = rag_search(chunk_index, query)
print(f"Q5: Prompt token count with chunked index: {q5_result['prompt_tokens']}")
print(f"Q5: Token difference: {q5_result['prompt_tokens']} vs {q3_result['prompt_tokens']}")
```
- Builds index on chunks
- Performs same RAG search
- Compares token usage

**Output (Q5 Answers):**
```
Q5: Prompt token count with chunked index: 1455
Q5: Token difference: 1455 vs 5728
```
- Insight: Chunking reduced tokens by ~3x because smaller documents are more selective

**Lines 195-199: Q6 - Agent with Tool Calling**
```python
q6_query = "How does the agentic loop work, and how is it different from plain RAG?"
q6_result = run_agent_with_search(index, q6_query)
print(f"Q6: Agent answer:\n{q6_result['answer']}\n")
print(f"Q6: Search was called {q6_result['search_calls']} times")
```
- Uses agent with search tool
- Counts tool invocations

**Output (Q6 Answers):**
```
Q6: Agent answer:
The Agentic Loop is different from plain RAG in that...
[full answer text]

Q6: Search was called 4 times
```

### Lines 217-218: Script Entry Point

```python
if __name__ == "__main__":
    main()
```
- Standard Python idiom to run `main()` only when script is executed directly (not imported)

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: GitHub Download (Q1)                                    │
│ GithubRepositoryDataReader → 136 markdown files                  │
│                            → Filter to 72 lessons               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                         documents
                             │
        ┌────────────────────┴───────────────────┐
        │                                        │
        ▼                                        ▼
┌──────────────────────────┐         ┌──────────────────────────┐
│ STEP 2: Indexing         │         │ STEP 4: Chunking         │
│ Index(content, filename) │         │ chunk_documents()        │
│ → Full document index    │         │ → 295 chunks             │
└─────────┬────────────────┘         └────────┬─────────────────┘
          │                                   │
          │                            chunked_documents
          │                                   │
          ├───────────────────┬───────────────┤
          │                   │               │
          ▼                   ▼               ▼
    ┌─────────────┐  ┌─────────────────┐  ┌──────────────────┐
    │ Q2: Search  │  │ Q3: RAG Search  │  │ Q5: Chunk Index  │
    │ Find top    │  │ (5728 tokens)   │  │ RAG Search       │
    │ lesson file │  │                 │  │ (1455 tokens)    │
    └─────────────┘  └─────────────────┘  └──────────────────┘
          │                   │                    │
          ├───────────────────┼────────────────────┤
          │                   │                    │
          └───────────────────┼────────────────────┘
                              │
                              ▼
                    ┌──────────────────────┐
                    │ Q6: Agent with Tool  │
                    │ Tool calls: 4 times  │
                    │ Iterative search     │
                    └──────────────────────┘
```

---

## Homework Questions Mapping

### Q1: How many lesson pages?
**Code Block:** `load_lesson_documents()`
**Output:** `72`
**Meaning:** 72 markdown files under `/lessons/` folders in the GitHub repository

---

### Q2: Indexing and searching
**Code Blocks:** `build_index()` + `get_first_search_filename()`
**Output:** `01-agentic-rag/lessons/14-agentic-loop.md`
**Meaning:** When searching for "How does the agentic loop keep calling the model until it stops?", the top result is lesson 14 about agentic loops

---

### Q3: RAG
**Code Block:** `rag_search(index, query)`
**Output:** `5728` prompt tokens
**Meaning:** When feeding 3 full documents as context to the LLM, the total prompt (with context) uses 5728 tokens

---

### Q4: Chunking
**Code Block:** `chunk_documents(documents, size=2000, step=1000)`
**Output:** `295` chunks
**Meaning:** Breaking 72 documents into overlapping chunks of 2000 chars (with 1000 char overlap) creates 295 smaller chunks

---

### Q5: RAG with chunking
**Code Block:** `rag_search(chunk_index, query)`
**Output:** `1455` prompt tokens (vs 5728 without chunking = 3x fewer)
**Meaning:** When retrieving from chunks, the selected chunks are smaller/more selective, resulting in ~3x less context and thus fewer tokens

---

### Q6: Turning it into an agent
**Code Block:** `run_agent_with_search(index, q6_query)`
**Output:** `4` search calls
**Meaning:** The LLM with tool access performed 4 separate searches with different keywords before providing the final answer, iteratively gathering evidence

---

## Key Insights and Importance

### Why This Matters

1. **Q1 (Loading)**: Demonstrates programmatic data acquisition from external sources
   - **Importance**: Real-world LLM systems need to work with live data

2. **Q2 (Indexing)**: Shows efficient retrieval over large datasets
   - **Importance**: Search is the foundation of RAG

3. **Q3 (RAG)**: Demonstrates context-augmented LLM prompting
   - **Importance**: RAG significantly improves accuracy for domain-specific questions

4. **Q4 (Chunking)**: Shows how to prepare data for efficient retrieval
   - **Importance**: Chunking affects both relevance and token efficiency

5. **Q5 (Token Counting)**: Demonstrates cost optimization through smarter chunking
   - **Importance**: LLM costs scale with tokens; optimization is critical for production

6. **Q6 (Agents)**: Shows how to build systems where LLMs actively gather evidence
   - **Importance**: Agents are the future of AI systems - they decide what to do rather than just answering directly

### Data Transformations Summary

```
Raw GitHub Files (136)
    ↓ filter
Documents (72) {content, filename}
    ├→ Index for searching
    │   ↓ query
    └→ Search results (3 docs)
        ↓ build context
        ↓ add to prompt
        ↓ call LLM
        ↓ extract answer + token count
```

