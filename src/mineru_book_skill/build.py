"""
One-click build: PDF -> split -> MinerU -> merge -> analyze -> store -> export
"""
import os
import time
from .pdf_splitter import split_pdf, get_page_count
from .mineru_client import process_file
from .merger import merge_markdown
from .structure_analyzer import analyze_structure
from .kb_storage import save_structured_doc
from .export_kb import export
from .config import DATA_DIR, MINERU_MAX_PAGES


def build(
    pdf_path: str,
    book_name: str = None,
    output_dir: str = None,
    book_title: str = "",
    book_author: str = "",
    max_pages: int = MINERU_MAX_PAGES,
    skip_export: bool = False,
    keep_chunks: bool = False,
    verbose: bool = True,
) -> dict:
    """Full build pipeline. Returns dict with paths and stats."""
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if book_name is None:
        book_name = os.path.splitext(os.path.basename(pdf_path))[0]

    base = output_dir or DATA_DIR
    book_dir = os.path.join(base, book_name)
    chunk_dir = os.path.join(book_dir, "chunks")
    markdown_dir = os.path.join(book_dir, "markdown")
    merged_path = os.path.join(book_dir, "merged.md")
    structured_path = os.path.join(book_dir, "structured.json")

    os.makedirs(book_dir, exist_ok=True)

    # Step 1: Split
    total_pages = get_page_count(pdf_path)
    if verbose:
        print(f"\n{'='*60}")
        print(f"Document: {os.path.basename(pdf_path)}")
        print(f"Total pages: {total_pages}")
        print(f"{'='*60}")

    chunks = split_pdf(pdf_path, chunk_dir, max_pages=max_pages)
    if verbose:
        print(f"\n[Step 1] PDF split into {len(chunks)} chunk(s)")

    # Step 2: MinerU
    if verbose:
        print(f"\n[Step 2] Processing {len(chunks)} chunk(s) with MinerU API...")
    md_files = []
    for i, chunk in enumerate(chunks):
        if verbose:
            print(f"\n  --- Chunk {i + 1}/{len(chunks)}: pages {chunk['page_start']}-{chunk['page_end']} ---")
        chunk_md_dir = os.path.join(markdown_dir, f"chunk_{i + 1:03d}")
        try:
            md_path = process_file(chunk["path"], chunk_md_dir)
            md_files.append(md_path)
        except Exception as e:
            print(f"  ERROR processing chunk {i + 1}: {e}")
            continue
        if i < len(chunks) - 1:
            time.sleep(3)

    if not md_files:
        raise RuntimeError("All chunks failed to process")

    # Step 3: Merge
    if verbose:
        print(f"\n[Step 3] Merging {len(md_files)} markdown files...")
    merge_markdown(sorted(md_files), merged_path)

    with open(merged_path, "r", encoding="utf-8") as f:
        full_md = f.read()
    if verbose:
        print(f"  Merged markdown: {len(full_md):,} chars")

    # Step 4: Structure analysis
    if verbose:
        print(f"\n[Step 4] Analyzing document structure with LLM...")
    structured = analyze_structure(full_md, book_title=book_title, book_author=book_author)

    # Step 5: Save
    if verbose:
        print(f"\n[Step 5] Saving structured document...")
    save_structured_doc(structured, full_md, structured_path)

    # Step 6: Export to kb/
    kb_path = None
    if not skip_export:
        if verbose:
            print(f"\n[Step 6] Exporting knowledge base...")
        kb_path = export(book_name, data_dir=base)

    # Cleanup chunks if not keeping
    if not keep_chunks and os.path.isdir(chunk_dir):
        import shutil
        shutil.rmtree(chunk_dir, ignore_errors=True)

    result = {
        "book_name": book_name,
        "total_pages": total_pages,
        "chunks": len(chunks),
        "toc_count": len(structured.get("toc", [])),
        "structured_path": structured_path,
        "kb_path": kb_path,
        "merged_path": merged_path,
    }

    if verbose:
        print(f"\n{'='*60}")
        print(f"Build complete!")
        print(f"  Book: {structured.get('title', book_name)}")
        print(f"  Sections: {result['toc_count']}")
        if kb_path:
            print(f"  KB: {kb_path}")
        print(f"{'='*60}")

    return result
