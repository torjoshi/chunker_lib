"""Tests for the stats module.

Verifies per-level stat computation, edge cases (empty input, single
chunk), and orphan detection logic.
"""

import pytest

from chunking_lib.analysis.stats import LevelStats, compute_stats
from chunking_lib.models.chunk import Chunk


def _make_chunks(texts_by_level: dict[int, list[str]]) -> list[Chunk]:
    """Build a flat chunk list from a level → texts mapping (no parent links)."""
    chunks = []
    for level, texts in texts_by_level.items():
        for text in texts:
            chunks.append(Chunk(text=text, level=level))
    return chunks


def test_empty_input_returns_empty_dict():
    assert compute_stats([]) == {}


def test_single_root_chunk():
    chunks = [Chunk(text="hello world", level=0)]
    stats = compute_stats(chunks)
    assert set(stats.keys()) == {0}
    ls = stats[0]
    assert ls.count == 1
    assert ls.min_chars == 11
    assert ls.max_chars == 11
    assert ls.mean_chars == 11.0
    assert ls.std_dev == 0.0
    assert ls.orphan_count == 0


def test_stats_computed_per_level():
    chunks = _make_chunks({0: ["a" * 100], 1: ["b" * 40, "c" * 60], 2: ["d" * 10] * 4})
    stats = compute_stats(chunks)
    assert set(stats.keys()) == {0, 1, 2}
    assert stats[0].count == 1
    assert stats[1].count == 2
    assert stats[2].count == 4


def test_min_max_correct():
    chunks = _make_chunks({1: ["ab", "abcd", "abcdef"]})
    stats = compute_stats(chunks)
    ls = stats[1]
    assert ls.min_chars == 2
    assert ls.max_chars == 6


def test_mean_correct():
    chunks = _make_chunks({1: ["ab", "abcd"]})  # sizes 2, 4
    stats = compute_stats(chunks)
    assert stats[1].mean_chars == pytest.approx(3.0)


def test_std_dev_correct():
    # sizes 2 and 4 → mean=3, pstdev=1
    chunks = _make_chunks({1: ["ab", "abcd"]})
    stats = compute_stats(chunks)
    assert stats[1].std_dev == pytest.approx(1.0)


def test_orphan_detected_when_parent_id_missing():
    root = Chunk(text="root", level=0)
    orphan = Chunk(text="orphan", level=1, parent_id="nonexistent-id")
    stats = compute_stats([root, orphan])
    assert stats[1].orphan_count == 1


def test_orphan_detected_when_parent_id_none_at_level_gt_0():
    chunk = Chunk(text="no parent", level=1, parent_id=None)
    stats = compute_stats([chunk])
    assert stats[1].orphan_count == 1


def test_no_orphans_with_valid_parent_links():
    root = Chunk(text="root", level=0)
    child = Chunk(text="child", level=1, parent_id=root.id)
    stats = compute_stats([root, child])
    assert stats[0].orphan_count == 0
    assert stats[1].orphan_count == 0


def test_works_with_hierarchical_chunker_output():
    from chunking_lib.chunkers.hierarchical import HierarchicalChunker

    text = "Section one.\n\nParagraph one.\nParagraph two.\n\nSection two."
    chunks = HierarchicalChunker().chunk(text)
    stats = compute_stats(chunks)
    assert 0 in stats
    assert all(ls.orphan_count == 0 for ls in stats.values())
