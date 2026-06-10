import os
from typing import Any, Dict, List

import json
from dotenv import load_dotenv
from gitsource import GithubRepositoryDataReader, chunk_documents
from groq import Groq
from minsearch import Index
from toyaikit.tools import Tools

BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY is not set in the environment or .env file")

MODEL_NAME = "llama-3.1-8b-instant"

groq_client = Groq(api_key=GROQ_API_KEY)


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


def build_index(documents: List[Dict[str, str]]) -> Index:
    index = Index(
        text_fields=["content"],
        keyword_fields=["filename"],
    )
    index.fit(documents)
    return index


def get_first_search_filename(index: Index, query: str) -> str:
    results = index.search(query, num_results=1)
    if not results:
        return "No results found"
    return results[0].get("filename", "Unknown")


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


if __name__ == "__main__":
    main()
