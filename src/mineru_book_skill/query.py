"""
Two-stage query:
Stage 1: LLM reads TOC + summaries -> selects most relevant chapters
Stage 2: Load full chapter content -> LLM answers based on content
"""

import os
import json
from openai import OpenAI
from .kb_storage import load_structured_doc, list_books
from .config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, get_effective_max_tokens, DATA_DIR

MAX_CHAPTER_CHARS = 15000


def _build_toc_context(doc: dict, max_sections: int = 50) -> str:
    lines = []
    for entry in doc["toc"][:max_sections]:
        indent = "  " * (entry.get("level", 1) - 1)
        lines.append(
            f"[{entry['chapter_id']}] {indent}{entry['title']}\n"
            f"    Summary: {entry.get('summary', '(none)')}"
        )
    if len(doc["toc"]) > max_sections:
        lines.append(f"\n... {len(doc['toc']) - max_sections} more sections not shown")
    return "\n\n".join(lines)


def query(question: str, doc: dict, top_k: int = 3) -> dict:
    """Two-stage query. Returns {relevant_sections, answer}."""
    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    max_tok = get_effective_max_tokens()
    toc_context = _build_toc_context(doc)

    # Stage 1: Chapter matching
    print("\n[Stage 1] Matching chapters to question...")
    stage1_prompt = f"""You are a research assistant. Below is the TOC and section summaries of a document:

{toc_context}

User question: "{question}"

Based on the TOC and summaries, find the most relevant sections (max {top_k}).
Return a JSON array: [{{"chapter_id": "...", "title": "...", "relevance_reason": "..."}}]
Return ONLY the JSON array."""

    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a document retrieval expert. Return JSON only."},
            {"role": "user", "content": stage1_prompt},
        ],
        temperature=0.1,
        max_tokens=max_tok,
    )

    result_text = resp.choices[0].message.content.strip()
    if result_text.startswith("```"):
        result_text = result_text.split("\n", 1)[1].rsplit("\n```", 1)[0]
    relevant = json.loads(result_text)

    print(f"  Found {len(relevant)} relevant section(s):")
    for r in relevant:
        print(f"    [{r['chapter_id']}] {r['title']}")

    # Stage 2: Full content reading
    print(f"\n[Stage 2] Reading full content and answering...")
    chapter_contents = []
    for r in relevant:
        cid = r["chapter_id"]
        content = None
        for entry in doc["toc"]:
            if entry["chapter_id"] == cid:
                start = entry["start_offset"]
                end = entry["end_offset"]
                content = doc["full_markdown"][start:end]
                break
        if content is None:
            continue
        if len(content) > MAX_CHAPTER_CHARS:
            content = content[:MAX_CHAPTER_CHARS] + "\n\n...(truncated)..."
        chapter_contents.append(f"## [{cid}] {r['title']}\n\n{content}")

    full_context = "\n\n---\n\n".join(chapter_contents)

    stage2_prompt = f"""Based on the following document sections:

{full_context}

Please answer the user's question: "{question}"

Requirements:
1. Answer directly with specific details
2. Cite chapter/section titles where applicable
3. Note if the content is insufficient to fully answer"""

    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a professional academic research assistant. Answer based on provided content only."},
            {"role": "user", "content": stage2_prompt},
        ],
        temperature=0.3,
        max_tokens=8192,
    )

    answer = resp.choices[0].message.content
    if answer is None:
        answer = "(Model did not return content. The reasoning model may need higher max_tokens.)"

    return {"question": question, "relevant_sections": relevant, "answer": answer}


def interactive_query(structured_path: str) -> None:
    """Interactive query loop."""
    doc = load_structured_doc(structured_path)
    print(f"\nDocument: {doc.get('title', 'Unknown')}")
    print(f"Sections: {len(doc.get('toc', []))}")
    print("\nEnter your question (or 'quit' to exit):")

    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in ("quit", "exit", "q"):
            break
        if not q:
            continue
        result = query(q, doc)
        print(f"\n{'─' * 60}")
        print(result["answer"])
        print(f"\n{'─' * 60}")
        print(f"Relevant sections: {[s['chapter_id'] + ' ' + s['title'] for s in result['relevant_sections']]}")


def query_book(question: str, book_path: str, top_k: int = 3) -> dict:
    """Single-shot query against a structured.json or kb path."""
    doc = load_structured_doc(book_path)
    return query(question, doc, top_k=top_k)
