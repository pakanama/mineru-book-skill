import os
from pypdf import PdfReader, PdfWriter
from .config import MINERU_MAX_PAGES


def get_page_count(pdf_path: str) -> int:
    reader = PdfReader(pdf_path)
    return len(reader.pages)


def split_pdf(pdf_path: str, output_dir: str, max_pages: int = MINERU_MAX_PAGES) -> list[dict]:
    """将PDF按max_pages分割，返回每个chunk的元信息列表"""
    os.makedirs(output_dir, exist_ok=True)

    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    chunks = []

    for i, start in enumerate(range(0, total_pages, max_pages)):
        end = min(start + max_pages, total_pages)
        writer = PdfWriter()

        for page_num in range(start, end):
            writer.add_page(reader.pages[page_num])

        chunk_filename = f"chunk_{i + 1:03d}_p{start + 1}-p{end}.pdf"
        chunk_path = os.path.join(output_dir, chunk_filename)
        with open(chunk_path, "wb") as f:
            writer.write(f)

        chunks.append({
            "index": i,
            "path": chunk_path,
            "filename": chunk_filename,
            "page_start": start + 1,
            "page_end": end,
            "page_count": end - start,
        })

    return chunks


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python pdf_splitter.py <pdf_path>")
        sys.exit(1)

    pdf = sys.argv[1]
    total = get_page_count(pdf)
    print(f"Total pages: {total}")

    out = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "test", "chunks")
    chunks = split_pdf(pdf, out)
    print(f"Split into {len(chunks)} chunks:")
    for c in chunks:
        print(f"  {c['filename']}: pages {c['page_start']}-{c['page_end']} ({c['page_count']} pages)")
