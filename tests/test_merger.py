"""Tests for merger module."""

import os
import tempfile
from mineru_book_skill.merger import merge_markdown


def test_merge_markdown():
    with tempfile.TemporaryDirectory() as tmp:
        f1 = os.path.join(tmp, "a.md")
        f2 = os.path.join(tmp, "b.md")
        out = os.path.join(tmp, "merged.md")

        with open(f1, "w") as f:
            f.write("# Chapter 1\n\nContent A\n")
        with open(f2, "w") as f:
            f.write("# Chapter 2\n\nContent B\n")

        result = merge_markdown([f1, f2], out)
        assert "# Chapter 1" in result
        assert "# Chapter 2" in result
        assert os.path.isfile(out)


def test_merge_dedup_headers():
    with tempfile.TemporaryDirectory() as tmp:
        f1 = os.path.join(tmp, "a.md")
        f2 = os.path.join(tmp, "b.md")
        out = os.path.join(tmp, "merged.md")

        with open(f1, "w") as f:
            f.write("# Chapter 1\n\nText A\n")
        with open(f2, "w") as f:
            f.write("# Chapter 1\n\nText B\n")

        result = merge_markdown([f1, f2], out)
        assert result.count("# Chapter 1") == 1
