"""Tests for the TextLoader.

Verifies that .txt files are correctly loaded and that appropriate
errors are raised for missing or malformed files.
"""

import pytest

from chunking_lib.loaders.text_loader import TextLoader


def test_load_returns_file_content(tmp_path):
    f = tmp_path / "doc.txt"
    f.write_text("hello world", encoding="utf-8")
    assert TextLoader().load(str(f)) == "hello world"


def test_load_preserves_newlines(tmp_path):
    f = tmp_path / "doc.txt"
    f.write_text("line one\nline two\n", encoding="utf-8")
    assert TextLoader().load(str(f)) == "line one\nline two\n"


def test_load_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        TextLoader().load("/nonexistent/path/file.txt")
