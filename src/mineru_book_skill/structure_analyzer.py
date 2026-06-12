"""
LLM-driven structure analysis.

Strategy (avoids context overflow):
1. Regex-extract all markdown headings → build initial TOC skeleton (very short)
2. LLM cleans and completes TOC → chapter/section hierarchy and boundaries
3. Batch-generate summaries for each section via LLM
"""

import re
import json
from openai import OpenAI
from .config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, get_effective_max_tokens

CHAPTER_PATTERN = re.compile(r'第[一二三四五六七八九十\d]+章')
SECTION_PATTERN = re.compile(r'^(\d+)\.(\d+)(?:\.(\d+))?')
PAGE_PREFIX_PATTERN = re.compile(r'^\d{3,4}\s+')


def extract_headings(markdown_text: str) -> list[dict]:
    """Extract all headings from markdown."""
    headings = []
    lines = markdown_text.split("\n")
    offset = 0

    for i, line in enumerate(lines):
        match = re.match(r"^(#{1,6})\s+(.+)", line)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()
            if len(title) >= 2 and not title.startswith("!"):
                char_offset = markdown_text.index(line, offset)
                offset = char_offset + len(line)
                headings.append({
                    "level": level, "title": title,
                    "line_number": i, "char_offset": char_offset,
                })
    return headings


def _build_toc_skeleton(headings: list[dict]) -> str:
    lines = []
    for i, h in enumerate(headings):
        indent = "  " * (h["level"] - 1)
        lines.append(f"[{i}] {indent}{'#' * h['level']} {h['title']}")
    return "\n".join(lines)


def _filter_and_classify(headings: list[dict]) -> list[dict]:
    """Filter and classify headings by semantic level."""
    result = []
    for idx, h in enumerate(headings):
        title = h["title"]
        clean_title = PAGE_PREFIX_PATTERN.sub("", title).strip()

        if CHAPTER_PATTERN.search(clean_title):
            semantic_level = 1
            ch_match = re.search(r'第([一二三四五六七八九十\d]+)章', clean_title)
            ch_num = ch_match.group(1) if ch_match else "?"
            chapter_id = _cn_num_to_arabic(ch_num)
        else:
            sec_match = SECTION_PATTERN.match(clean_title)
            if sec_match:
                parts = [p for p in sec_match.groups() if p]
                semantic_level = len(parts) + 1
                chapter_id = ".".join(parts)
            else:
                if re.match(r'^\d+[\.\s]', clean_title):
                    semantic_level = h["level"]
                    chapter_id = clean_title.split()[0] if " " in clean_title else f"sec_{idx}"
                else:
                    if len(clean_title) < 4 or clean_title in ["现代分子生物学", "目录", "Modern Molecular Biology"]:
                        continue
                    semantic_level = h["level"]
                    chapter_id = f"front_{len(result)}"

        parent_id = None
        if semantic_level >= 2:
            for prev in reversed(result):
                if prev["semantic_level"] == semantic_level - 1:
                    parent_id = prev["chapter_id"]
                    break

        result.append({
            "title": clean_title, "raw_title": title,
            "semantic_level": semantic_level, "chapter_id": chapter_id,
            "parent_id": parent_id, "char_offset": h["char_offset"],
            "heading_index": idx,
        })
    return result


def _deduplicate(headings: list[dict]) -> list[dict]:
    """Remove TOC-page duplicates (keep body version without page prefix)."""
    seen = {}
    result = []
    for h in headings:
        cid = h["chapter_id"]
        if cid in seen:
            existing = result[seen[cid]]
            if PAGE_PREFIX_PATTERN.match(h["raw_title"]) and not PAGE_PREFIX_PATTERN.match(existing["raw_title"]):
                continue
            elif not PAGE_PREFIX_PATTERN.match(h["raw_title"]) and PAGE_PREFIX_PATTERN.match(existing["raw_title"]):
                result[seen[cid]] = h
                continue
            else:
                continue
        seen[cid] = len(result)
        result.append(h)
    return result


def _cn_num_to_arabic(cn: str) -> str:
    mapping = {'一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
               '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
               '十一': '11', '十二': '12'}
    return mapping.get(cn, cn)


def _batch_summarize(sections: list[dict], markdown_text: str, batch_size: int = 15) -> None:
    """Generate summaries in batches."""
    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    max_tok = get_effective_max_tokens()

    for batch_start in range(0, len(sections), batch_size):
        batch = sections[batch_start:batch_start + batch_size]
        batch_str_parts = []

        for s in batch:
            start = s["char_offset"]
            end = len(markdown_text)
            for other in sections:
                if other["char_offset"] > start:
                    end = min(end, other["char_offset"])
            content = markdown_text[start:end]
            preview = content[:3000]
            if len(content) > 3000:
                preview += "\n...(truncated)..."
            batch_str_parts.append(
                f"[{s['chapter_id']}] {s['title']}\nContent: {preview}\n"
            )

        batch_text = "\n---\n".join(batch_str_parts)
        prompt = f"""Summarize each section below in 100-200 words (Chinese), highlighting core concepts.

{batch_text}

Return ONLY a JSON array: [{{"chapter_id": "...", "summary": "..."}}, ...]"""

        print(f"    Batch {batch_start // batch_size + 1}: summarizing {len(batch)} sections...", flush=True)

        try:
            resp = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert academic summarizer. Return JSON only."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=max_tok,
            )
            result_text = resp.choices[0].message.content.strip()
            if result_text.startswith("```"):
                result_text = re.sub(r"^```\w*\n?", "", result_text)
                result_text = re.sub(r"\n```$", "", result_text)
            summaries = json.loads(result_text)
            summary_map = {s["chapter_id"]: s["summary"] for s in summaries}
            for s in batch:
                s["summary"] = summary_map.get(s["chapter_id"], "")
            print(f"      Done. ({len(summaries)} summaries)", flush=True)
        except Exception as e:
            print(f"      Batch failed: {e}", flush=True)
            for s in batch:
                s["summary"] = ""


def analyze_structure(markdown_text: str, book_title: str = "", book_author: str = "") -> dict:
    """Analyze markdown document structure."""
    print("  [1/4] Extracting headings from markdown...")
    headings = extract_headings(markdown_text)
    print(f"    Found {len(headings)} raw headings")

    print("  [2/4] Filtering and classifying...")
    classified = _filter_and_classify(headings)
    print(f"    Classified {len(classified)} headings")

    deduped = _deduplicate(classified)
    print(f"    After dedup: {len(deduped)} headings")

    toc = []
    for h in deduped:
        toc.append({
            "chapter_id": h["chapter_id"], "title": h["title"],
            "level": h["semantic_level"], "summary": "",
            "char_offset": h["char_offset"], "start_offset": h["char_offset"],
            "end_offset": 0, "section_parent": h.get("parent_id"),
        })

    for i, entry in enumerate(toc):
        if i + 1 < len(toc):
            entry["end_offset"] = toc[i + 1]["start_offset"]
        else:
            entry["end_offset"] = len(markdown_text)

    print(f"    TOC has {len(toc)} entries")

    level_filtered = [e for e in toc if e["level"] <= 3]
    print(f"    After level filter: {len(level_filtered)} entries")

    print(f"  [3/4] Generating summaries for {len(level_filtered)} sections in batches...")
    _batch_summarize(level_filtered, markdown_text, batch_size=15)

    success = sum(1 for e in level_filtered if e.get("summary"))
    print(f"    Summaries: {success}/{len(level_filtered)} successful")

    print("  [4/4] Building final structure...")

    # Auto-detect title from first heading if not provided
    if not book_title:
        for e in level_filtered:
            if e["level"] == 1 and len(e["title"]) > 3:
                book_title = e["title"]
                break
        if not book_title:
            book_title = "Untitled"

    return {"title": book_title, "author": book_author, "toc": level_filtered}
