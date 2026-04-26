"""Tests for the HtmlLoader.

Verifies that HTML tags are stripped, body text is preserved, and
script/style content is excluded from the output.
"""

import pytest

from chunking_lib.loaders.html_loader import HtmlLoader


def test_body_text_extracted(tmp_path):
    f = tmp_path / "doc.html"
    f.write_text("<html><body><p>Hello world</p></body></html>", encoding="utf-8")
    assert "Hello world" in HtmlLoader().load(str(f))


def test_tags_stripped(tmp_path):
    f = tmp_path / "doc.html"
    f.write_text("<h1>Title</h1><p>Body text.</p>", encoding="utf-8")
    result = HtmlLoader().load(str(f))
    assert "Title" in result
    assert "Body text." in result
    assert "<h1>" not in result
    assert "<p>" not in result


def test_script_content_excluded(tmp_path):
    f = tmp_path / "doc.html"
    f.write_text(
        "<body><p>Content</p><script>alert('xss')</script></body>",
        encoding="utf-8",
    )
    result = HtmlLoader().load(str(f))
    assert "Content" in result
    assert "alert" not in result


def test_style_content_excluded(tmp_path):
    f = tmp_path / "doc.html"
    f.write_text(
        "<head><style>body { color: red; }</style></head><body>Text</body>",
        encoding="utf-8",
    )
    result = HtmlLoader().load(str(f))
    assert "Text" in result
    assert "color" not in result


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        HtmlLoader().load(str(tmp_path / "nonexistent.html"))
