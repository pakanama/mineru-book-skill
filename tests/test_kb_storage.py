"""Tests for kb_storage module."""

import os
import tempfile
import json
from mineru_book_skill.kb_storage import save_structured_doc, load_structured_doc


def test_save_and_load():
    structured = {
        "title": "Test Book",
        "author": "Test Author",
        "toc": [
            {"chapter_id": "1", "title": "Intro", "level": 1, "summary": "The intro",
             "start_offset": 0, "end_offset": 100},
        ],
    }
    markdown = "# Test Book\n\nContent here."

    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "structured.json")
        save_structured_doc(structured, markdown, out)
        assert os.path.isfile(out)

        loaded = load_structured_doc(out)
        assert loaded["title"] == "Test Book"
        assert loaded["full_markdown"] == markdown
        assert len(loaded["toc"]) == 1
        assert loaded["toc"][0]["summary"] == "The intro"
