"""Tests for pdf_splitter module."""

import os
import tempfile
from pypdf import PdfWriter

from mineru_book_skill.pdf_splitter import get_page_count, split_pdf


def _create_test_pdf(path: str, pages: int):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)
    with open(path, "wb") as f:
        writer.write(f)


def test_get_page_count():
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        _create_test_pdf(tmp.name, 5)
        assert get_page_count(tmp.name) == 5
        os.unlink(tmp.name)


def test_split_pdf():
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        _create_test_pdf(tmp.name, 350)
        pdf_path = tmp.name

    with tempfile.TemporaryDirectory() as out_dir:
        chunks = split_pdf(pdf_path, out_dir, max_pages=200)
        assert len(chunks) == 2
        assert chunks[0]["page_count"] == 200
        assert chunks[1]["page_count"] == 150
        for c in chunks:
            assert os.path.isfile(c["path"])

    os.unlink(pdf_path)
