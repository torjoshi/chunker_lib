"""Tests for the PdfLoader.

Uses mocked PdfReader to avoid requiring real PDF fixtures while still
verifying page extraction, multi-page joining, and None-page handling.
"""

from unittest.mock import MagicMock, patch

from chunking_lib.loaders.pdf_loader import PdfLoader


def _make_page(text: str | None) -> MagicMock:
    """Create a mock PDF page that returns the given text."""
    page = MagicMock()
    page.extract_text.return_value = text
    return page


def test_single_page_text_extracted():
    with patch("chunking_lib.loaders.pdf_loader.PdfReader") as mock_cls:
        mock_cls.return_value.pages = [_make_page("Hello PDF")]
        assert PdfLoader().load("doc.pdf") == "Hello PDF"


def test_multiple_pages_joined_with_newline():
    with patch("chunking_lib.loaders.pdf_loader.PdfReader") as mock_cls:
        mock_cls.return_value.pages = [_make_page("Page one"), _make_page("Page two")]
        assert PdfLoader().load("doc.pdf") == "Page one\nPage two"


def test_none_page_becomes_empty_string():
    with patch("chunking_lib.loaders.pdf_loader.PdfReader") as mock_cls:
        mock_cls.return_value.pages = [_make_page("Text"), _make_page(None)]
        assert PdfLoader().load("doc.pdf") == "Text\n"


def test_empty_pdf_returns_empty_string():
    with patch("chunking_lib.loaders.pdf_loader.PdfReader") as mock_cls:
        mock_cls.return_value.pages = []
        assert PdfLoader().load("doc.pdf") == ""
