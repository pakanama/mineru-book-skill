<h1 align="center">📚 mineru-book-skill</h1>

<p align="center">
  <strong>Turn any PDF into a structured knowledge base — using MinerU VLM for parsing and LLMs for intelligent retrieval.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/MinerU-VLM-green?style=for-the-badge" alt="MinerU VLM">
  <img src="https://img.shields.io/badge/Agent_Skills-Open_Standard-blueviolet?style=for-the-badge" alt="Agent Skills">
  <img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="MIT License">
</p>

---

## Why

Traditional RAG chops documents into fixed-size chunks and retrieves by vector similarity. Humans don't read that way — we check the table of contents, locate the relevant chapter, and read it in full.

**mineru-book-skill simulates this human reading behavior:**

1. **Parse** the PDF with MinerU VLM — preserving tables, formulas, and images as high-quality markdown
2. **Analyze** the structure with an LLM — extract chapter hierarchy and generate summaries
3. **Export** to `TOC.md` + `sections/*.md` — a format any LLM can consume
4. **Query** with two-stage retrieval — first scan the TOC to find relevant sections, then read only those in full

No chunking. No vector databases. Just structured markdown and LLM-based retrieval.

[中文文档](README_zh.md)

---

## Quick Start

### 1. Install

```bash
pip install mineru-book-skill
```

### 2. Configure

```bash
export MINERU_API_TOKEN="your-token"   # Get from https://mineru.net
export LLM_API_KEY="sk-..."            # Any OpenAI-compatible API key
```

### 3. Build a knowledge base

```bash
mineru-book-skill build "textbook.pdf"
```

### 4. Query it

```bash
mineru-book-skill query --interactive
> What are the mechanisms of eukaryotic transcription regulation?
```

---

## Features

- **MinerU VLM parsing** — Superior PDF extraction (tables, formulas, images preserved as markdown)
- **LLM-based structure analysis** — Auto-detects chapter/section hierarchy, generates summaries
- **Two-stage retrieval** — TOC matching → full chapter reading (no vector DB needed)
- **Simple markdown output** — `TOC.md` + `sections/*.md` — readable by any LLM
- **Any OpenAI-compatible LLM** — DeepSeek, GPT-4o, or your own endpoint
- **Claude Code integration** — Install `SKILL.md` as a Claude Code skill
- **Handles large PDFs** — Auto-splits documents >200 pages for MinerU API

---

## CLI Reference

### `build` — Build a knowledge base

```bash
mineru-book-skill build [OPTIONS] PDF_PATH
```

| Option | Default | Description |
|--------|---------|-------------|
| `--book-name TEXT` | PDF filename | Custom book name |
| `--output-dir PATH` | `./data/` | Output root directory |
| `--book-title TEXT` | auto-detected | Book title override |
| `--book-author TEXT` | — | Book author override |
| `--max-pages INT` | `200` | Max pages per MinerU chunk |
| `--skip-export` | off | Skip kb/ export |
| `--keep-chunks` | off | Keep intermediate PDF chunks |

### `query` — Query a knowledge base

```bash
mineru-book-skill query [OPTIONS]
```

| Option | Description |
|--------|-------------|
| `--book PATH` | Path to structured.json or book name |
| `--list` | List available books |
| `--interactive` | Interactive Q&A session |
| `--question TEXT` | Single question |
| `--top-k INT` | Relevant chapters to retrieve (default: 3) |

### `config` — Check configuration

```bash
mineru-book-skill config --check    # Check prerequisites
mineru-book-skill config --show     # Show current config (secrets masked)
```

---

## Output Structure

```
data/<book-name>/
├── kb/
│   ├── TOC.md              # Table of contents with AI summaries (~30 KB)
│   └── sections/           # Individual section files (avg 5 KB each)
│       ├── 1.1.md
│       ├── 1.2.md
│       └── ...
├── structured.json          # Full structured document (programmatic access)
└── merged.md                # Raw merged markdown (debugging)
```

### Using with any LLM

1. Give `TOC.md` to the LLM with a question → it selects relevant section IDs
2. Read the corresponding `sections/<ID>.md` files → give them to the LLM for answering

Works with ChatGPT, Claude, Gemini, or any model that reads markdown.

---

## Using as a Claude Code Skill

```bash
# Copy SKILL.md to Claude Code skills directory
cp SKILL.md ~/.claude/skills/mineru-book-skill.md
```

Then invoke it:
```
/mineru-book-skill build "book.pdf"
/mineru-book-skill query --question "your question here"
```

---

## Configuration

See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for full reference.

| Variable | Required | Description |
|----------|----------|-------------|
| `MINERU_API_TOKEN` | Yes | MinerU API token |
| `LLM_API_KEY` | Yes | OpenAI-compatible API key |
| `LLM_BASE_URL` | No | LLM endpoint (default: DeepSeek) |
| `LLM_MODEL` | No | Model name (default: `deepseek-chat`) |
| `MINERU_BOOK_DATA_DIR` | No | Output directory (default: `./data/`) |

---

## FAQ

**Q: Why MinerU instead of local PDF parsers?**
MinerU's VLM mode produces the highest quality markdown — tables, formulas, and images are preserved with structure. Local parsers lose this fidelity.

**Q: How much does it cost?**
MinerU: 1000 pages/day free quota. LLM: ~$0.05-0.50 per book (summaries) + ~$0.001 per query.

**Q: How long does it take?**
~10-15 min for a 500-page textbook (MinerU parsing dominates). Subsequent runs use cached results.

**Q: Can it handle English books?**
Yes, but chapter detection regex is optimized for Chinese patterns (`第X章`). English book detection is in development.

---

## Limitations

- MinerU API: max 200 pages per request (larger PDFs auto-split)
- MinerU flattens all heading levels to `#` (hierarchy inferred from numbering)
- Chapter detection optimized for Chinese textbooks
- Reasoning models (DeepSeek-V4, o1) need higher `LLM_MAX_TOKENS`

---

## License

MIT © 2026 mineru-book-skill contributors
