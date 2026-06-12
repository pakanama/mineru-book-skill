---
name: mineru-book-skill
description: "Turn any PDF into a structured knowledge base: extract text via MinerU VLM, analyze chapter structure with LLM, and export to TOC + section files for two-stage retrieval. Use when studying a textbook, building a reference from a PDF, or creating a searchable knowledge base from documents."
---

# MinerU Book Skill

Convert PDF textbooks and documents into structured, LLM-queryable knowledge bases.

## Philosophy

Traditional RAG chunks documents into fixed-size fragments and retrieves by vector similarity. Humans don't read this way — we check the table of contents, locate relevant chapters, and read them in full.

**This skill simulates human reading behavior:**
1. Extract a clear table of contents with AI-generated summaries for each section
2. When asked a question, first scan the TOC to find relevant sections
3. Then read only those sections in full to answer

No chunking. No vector databases. Just structured markdown and LLM-based retrieval.

---

## Prerequisites

Set the following environment variables before use:

```bash
# Required
export MINERU_API_TOKEN="your-mineru-token"     # Get from https://mineru.net
export LLM_API_KEY="your-llm-api-key"           # OpenAI-compatible API key

# Optional (defaults shown)
export LLM_BASE_URL="https://api.deepseek.com"  # Any OpenAI-compatible endpoint
export LLM_MODEL="deepseek-chat"                # Model for structure analysis & query
export MINERU_BOOK_DATA_DIR="./data"            # Where KB outputs are stored
```

---

## Build Pipeline

### 1. Build from PDF

```bash
mineru-book-skill build /path/to/book.pdf
```

This runs the full pipeline:
1. **Split** — Divide PDF into ≤200 page chunks (MinerU API limit)
2. **Parse** — Submit each chunk to MinerU VLM for high-quality markdown extraction
3. **Merge** — Combine all chunk outputs into one markdown file
4. **Analyze** — LLM extracts chapter structure, classifies sections, generates summaries
5. **Store** — Save as structured JSON with TOC + full text + character offsets
6. **Export** — Generate `kb/TOC.md` + `kb/sections/*.md` files

### Options

```
--book-name TEXT      Custom name (default: PDF filename)
--output-dir PATH     Output root (default: $MINERU_BOOK_DATA_DIR or ./data/)
--book-title TEXT     Override detected book title
--book-author TEXT    Override detected book author
--max-pages INT       Max pages per chunk (default: 200)
--skip-export         Skip the kb/ export step
--keep-chunks         Keep intermediate PDF chunks
```

---

## Query Pipeline

### 2. Query a knowledge base

```bash
# Interactive mode
mineru-book-skill query --book "Book Name" --interactive

# Single question
mineru-book-skill query --question "What is DNA replication?"

# List available books
mineru-book-skill query --list
```

Two-stage retrieval:
1. **Stage 1 — Chapter Matching**: LLM reads the TOC + section summaries, returns the most relevant section IDs
2. **Stage 2 — Full Reading**: The full content of selected sections is loaded and sent to the LLM for answering

---

## Output Structure

```
data/<book-name>/
├── kb/
│   ├── TOC.md              # Table of contents with summaries (~30 KB)
│   └── sections/           # Individual section files (avg 5 KB each)
│       ├── 1.1.md
│       ├── 1.2.md
│       └── ...
├── structured.json          # Full structured document (programmatic access)
└── merged.md                # Raw merged markdown (for debugging)
```

### Using the output with any LLM

1. Give `TOC.md` to the LLM with a user question → LLM selects relevant section IDs
2. Read the corresponding `sections/<ID>.md` files → give them to the LLM for answering

This works with ChatGPT, Claude, Gemini, or any model that can read markdown.

---

## Examples

### Build a textbook

```bash
export MINERU_API_TOKEN="eyJ..."
export LLM_API_KEY="sk-..."

mineru-book-skill build "Molecular Biology.pdf" --book-title "Molecular Biology (5th Ed)"
```

Output:
```
============================================================
Document: Molecular Biology.pdf
Total pages: 502
============================================================

[Step 1] PDF split into 3 chunk(s)
[Step 2] Processing 3 chunk(s) with MinerU API...
  Chunk 1/3: Done (266,284 chars)
  Chunk 2/3: Done (298,099 chars)
  Chunk 3/3: Done (152,582 chars)
[Step 3] Merging 3 markdown files... (716,969 chars)
[Step 4] Analyzing document structure with LLM...
  165 sections, 165/165 summaries successful
[Step 5] Saving structured document...
[Step 6] Exporting knowledge base...
  TOC: 32 KB | Sections: 63 | Avg: 5 KB

Build complete! KB available at: ./data/Molecular Biology/kb/
```

### Query the textbook

```bash
mineru-book-skill query --question "What are the mechanisms of eukaryotic transcription regulation?"
```

Output:
```
[Stage 1] Matching chapters to question...
  Found 3 relevant section(s):
    [8] 真核基因表达调控
    [3.6] 真核生物 RNA 聚合酶与 RNA 转录
    [1.3] 分子生物学主要研究内容

[Stage 2] Reading full content and answering...
  (detailed answer with chapter citations)
```

---

## Configuration Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MINERU_API_TOKEN` | Yes | — | MinerU API token from mineru.net |
| `LLM_API_KEY` | Yes | — | OpenAI-compatible API key |
| `LLM_BASE_URL` | No | `https://api.deepseek.com` | LLM API base URL |
| `LLM_MODEL` | No | `deepseek-chat` | Model name |
| `LLM_MAX_TOKENS` | No | `8192` | Max tokens for LLM calls |
| `MINERU_BOOK_DATA_DIR` | No | `./data/` | KB output directory |

---

## Limitations

- MinerU API: max 200 pages per request (larger PDFs are auto-split)
- Chinese textbooks work best (regex patterns for "第X章" chapter detection)
- MinerU flattens all headings to `#` level (hierarchy inferred from numbering patterns)
- Reasoning models (DeepSeek-V4, o1) need higher `LLM_MAX_TOKENS` (set to 16384+)

---

## Troubleshooting

**"Task not found" from MinerU**: The task may have expired. Re-run the build — cached results are reused automatically.

**Empty LLM responses**: If using a reasoning model (deepseek-v4-*), increase `LLM_MAX_TOKENS` to 16384+. Reasoning tokens consume from the max_tokens budget.

**Missing sections in export**: Some chapter headings may not match the TOC. Check `merged.md` for the actual heading text and compare with `structured.json`.
