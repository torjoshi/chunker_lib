"""Tests for the MarkdownLoader.

Verifies that Markdown markup is stripped and semantic content is
preserved, including headings, paragraphs, and list items.
"""

import pytest

from chunking_lib.loaders.markdown_loader import MarkdownLoader


def test_plain_text_preserved(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("Hello world", encoding="utf-8")
    assert "Hello world" in MarkdownLoader().load(str(f))


def test_heading_markup_stripped(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("# My Heading\n\nSome text.", encoding="utf-8")
    result = MarkdownLoader().load(str(f))
    assert "My Heading" in result
    assert "#" not in result


def test_bold_markup_stripped(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("**bold text** here", encoding="utf-8")
    result = MarkdownLoader().load(str(f))
    assert "bold text" in result
    assert "**" not in result


def test_list_items_preserved(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("- item one\n- item two\n- item three", encoding="utf-8")
    result = MarkdownLoader().load(str(f))
    assert "item one" in result
    assert "item two" in result


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        MarkdownLoader().load(str(tmp_path / "nonexistent.md"))
