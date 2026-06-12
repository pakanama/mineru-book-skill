"""Export structured doc to TOC.md + sections/*.md files."""

import os
import re
from .kb_storage import load_structured_doc
from .config import DATA_DIR


def export(book_name: str, data_dir: str = None) -> str:
    """Export a built book to TOC + section files. Returns output directory path."""
    base = data_dir or DATA_DIR
    json_path = os.path.join(base, book_name, "structured.json")
    merged_path = os.path.join(base, book_name, "merged.md")

    if not os.path.isfile(json_path) or not os.path.isfile(merged_path):
        raise FileNotFoundError(
            f"Book '{book_name}' not found in {base}. Run build first."
        )

    doc = load_structured_doc(json_path)
    with open(merged_path, "r", encoding="utf-8") as f:
        md = f.read()

    # Split by # headings
    hp = re.compile(r'^#\s+(.+)', re.MULTILINE)
    matches = list(hp.finditer(md))
    micro = []
    for i, m in enumerate(matches):
        title = m.group(1).strip()
        start = m.end() + 1
        end = matches[i + 1].start() if i + 1 < len(matches) else len(md)
        content = md[start:end].strip()
        if len(content) >= 100:
            micro.append((title, content))

    # Filter academic sections
    academic = [e for e in doc["toc"] if not e["chapter_id"].startswith("front_")]

    out_dir = os.path.join(base, book_name, "kb")
    sections_dir = os.path.join(out_dir, "sections")
    os.makedirs(sections_dir, exist_ok=True)

    toc_entries = []
    sizes = []

    for entry in academic:
        cid = entry["chapter_id"]
        level = entry.get("level", 1)
        title = re.sub(r'^\d{3,4}\s+', '', entry["title"].strip()).strip()
        summary = entry.get("summary", "") or ""

        tk = re.sub(r'[（(].*[)）]', '', title).replace(" ", "")[:15]
        matched = []
        for mt, mc in micro:
            mc_title = re.sub(r'^\d{3,4}\s+', '', mt).strip()
            mk = re.sub(r'[（(].*[)）]', '', mc_title).replace(" ", "")[:15]
            if tk and mk and (tk == mk or tk in mk or mk in tk):
                matched.append(mc)

        if matched:
            merged = "\n\n".join(matched)
        else:
            start = entry.get("start_offset", entry.get("char_offset", -1))
            end = entry.get("end_offset", -1)
            if start >= 0 and end > start:
                merged = md[start:end].strip()
            else:
                continue

        if len(merged) < 200:
            continue

        safe = re.sub(r'[\\/:*?"<>|]', "_", cid)
        sp = os.path.join(sections_dir, f"{safe}.md")

        lines = [f"# [{cid}] {title}", ""]
        if summary:
            lines.append(f"> {summary}")
            lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(merged)

        with open(sp, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        sizes.append((cid, title, os.path.getsize(sp)))
        toc_entries.append({"id": cid, "title": title, "level": level, "summary": summary})

    # Write TOC.md
    toc_lines = [
        f"# {doc['title']} — Table of Contents",
        "",
        f"> {len(toc_entries)} searchable sections | Content: `sections/[ID].md`",
        "",
        "## Usage",
        "",
        "1. Read the TOC + summaries below, select the most relevant section IDs for the user question",
        "2. Read `sections/<ID>.md` for full content",
        "3. Answer based on the full section content",
        "",
        "---",
        "",
    ]

    for e in toc_entries:
        indent = "  " * (e.get("level", 1) - 1)
        title = e["title"][:80]
        summary = e.get("summary", "")[:200]
        toc_lines.append(f"{indent}- **[{e['id']}]** {title}")
        if summary:
            toc_lines.append(f"{indent}  > {summary}")
        toc_lines.append("")

    tp = os.path.join(out_dir, "TOC.md")
    with open(tp, "w", encoding="utf-8") as f:
        f.write("\n".join(toc_lines))

    total_kb = sum(s[2] for s in sizes) / 1024
    avg_kb = total_kb / len(sizes) if sizes else 0
    mx = max(sizes, key=lambda x: x[2]) if sizes else ("", "", 0)
    print(f"TOC: {os.path.getsize(tp)/1024:.0f} KB")
    print(f"Sections: {len(sizes)} | Total: {total_kb:.0f} KB | Avg: {avg_kb:.0f} KB | Max: [{mx[0]}] {mx[2]/1024:.0f} KB")
    return out_dir
