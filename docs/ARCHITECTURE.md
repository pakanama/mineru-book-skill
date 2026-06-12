# Architecture

## Pipeline

```
[PDF] → pdf_splitter → [chunks] → mineru_client → [markdown chunks]
                                                        ↓
[TOC.md + sections/] ← export_kb ← [structured JSON] ← structure_analyzer
                                      ↓
                                 [query.py] → two-stage LLM Q&A
```

## Module Responsibilities

| Module | Purpose |
|--------|---------|
| `pdf_splitter.py` | Split PDF into ≤200 page chunks using `pypdf` |
| `mineru_client.py` | Submit chunks to MinerU API, poll, download markdown |
| `merger.py` | Merge multiple markdown outputs, deduplicate overlapping headers |
| `structure_analyzer.py` | Extract headings, classify chapter/section hierarchy, batch-generate summaries via LLM |
| `kb_storage.py` | Save/load structured JSON with TOC, summaries, and full markdown |
| `export_kb.py` | Export structured doc to TOC.md + sections/*.md |
| `build.py` | Orchestrate full pipeline (split → parse → merge → analyze → export) |
| `query.py` | Two-stage retrieval: TOC matching → full chapter reading → LLM answer |
| `cli.py` | Click-based CLI (`build`, `query`, `config` commands) |
| `config.py` | Environment-variable-based configuration |

## Two-Stage Query Design

```
User question
     ↓
Stage 1 (coarse): LLM reads TOC + section summaries → selects top-K relevant section IDs
     ↓
Stage 2 (fine): Load full content of selected sections → LLM answers with citations
```

This avoids chunk-based vector retrieval entirely. Sections are the atomic unit of retrieval, matching how humans read books.

## MinerU API Constraints

- Max 200 pages per request
- Max 200 MB file size per upload
- Results cached for ~24 hours
- VLM mode produces highest quality (tables, formulas, images preserved in markdown)
- All headings are output as `#` level (hierarchy inferred from numbering patterns)

## LLM Integration

The system uses any OpenAI-compatible API. A `get_effective_max_tokens()` helper detects reasoning models (DeepSeek-V4, o1) and increases the token budget to accommodate reasoning tokens.
