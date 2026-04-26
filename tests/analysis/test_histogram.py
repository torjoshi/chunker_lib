"""Tests for the histogram module.

Verifies terminal rendering (via captured Console output), JSON
serialization, and PNG export (skipped if matplotlib absent).
"""

import json
from io import StringIO

import pytest
from rich.console import Console

from chunking_lib.analysis.histogram import render_terminal, render_png, to_json
from chunking_lib.analysis.stats import compute_stats
from chunking_lib.models.chunk import Chunk


def _sample_stats():
    """Build stats from a simple two-level chunk tree."""
    root = Chunk(text="root " * 100, level=0)
    children = [Chunk(text="child " * 20, level=1, parent_id=root.id) for _ in range(3)]
    return compute_stats([root] + children)


def test_render_terminal_does_not_raise():
    console = Console(file=StringIO(), highlight=False)
    render_terminal(_sample_stats(), console=console)


def test_render_terminal_empty_stats_shows_message():
    out = StringIO()
    console = Console(file=out, highlight=False)
    render_terminal({}, console=console)
    assert "No chunk statistics" in out.getvalue()


def test_render_terminal_contains_level_numbers():
    out = StringIO()
    console = Console(file=out, highlight=False)
    render_terminal(_sample_stats(), console=console)
    output = out.getvalue()
    assert "0" in output
    assert "1" in output


def test_render_terminal_contains_count():
    out = StringIO()
    console = Console(file=out, highlight=False)
    render_terminal(_sample_stats(), console=console)
    assert "3" in out.getvalue()  # three level-1 chunks


def test_to_json_is_serializable():
    result = to_json(_sample_stats())
    assert isinstance(json.dumps(result), str)


def test_to_json_keys_are_strings():
    result = to_json(_sample_stats())
    assert all(isinstance(k, str) for k in result.keys())


def test_to_json_contains_expected_fields():
    result = to_json(_sample_stats())
    for level_data in result.values():
        assert set(level_data.keys()) >= {
            "level", "count", "min_chars", "max_chars",
            "mean_chars", "std_dev", "orphan_count",
        }


def test_to_json_empty_stats():
    assert to_json({}) == {}


@pytest.mark.skipif(
    not __import__("importlib").util.find_spec("matplotlib"),
    reason="matplotlib not installed",
)
def test_render_png_creates_file(tmp_path):
    path = str(tmp_path / "stats.png")
    render_png(_sample_stats(), path=path)
    import os
    assert os.path.exists(path)
    assert os.path.getsize(path) > 0


def test_render_png_raises_without_matplotlib(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "matplotlib", None)
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", None)
    with pytest.raises(ImportError, match="matplotlib"):
        render_png(_sample_stats(), path="out.png")
