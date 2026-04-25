"""Tests for the HierarchicalChunker.

Verifies hierarchical chunking behavior, respects max_chunk_size,
deals with edge cases, and produces correct tree structures.
"""

import json

from chunking_lib.chunkers.hierarchical import HierarchicalChunker


def test_empty_text_returns_root_only():
    chunks = HierarchicalChunker().chunk("")
    assert len(chunks) == 1
    assert chunks[0].level == 0
    assert chunks[0].children == []


def test_single_paragraph_no_split():
    text = "Just one block of text with no boundaries at all"
    chunks = HierarchicalChunker().chunk(text)
    assert len(chunks) == 1
    assert chunks[0].text == text


def test_sections_split_on_double_newline():
    text = "Section one.\n\nSection two.\n\nSection three."
    chunks = HierarchicalChunker().chunk(text)
    root = chunks[0]
    assert len(root.children) == 3
    assert root.children[0].text == "Section one."
    assert root.children[2].text == "Section three."


def test_paragraph_split_within_section():
    text = "Intro.\n\nPara one.\nPara two.\nPara three."
    chunks = HierarchicalChunker().chunk(text)
    root = chunks[0]
    # second section should be split into paragraphs
    second = root.children[1]
    assert len(second.children) == 3


def test_parent_child_ids_linked():
    text = "Alpha.\n\nBeta."
    chunks = HierarchicalChunker().chunk(text)
    root = chunks[0]
    for child in root.children:
        assert child.parent_id == root.id
        assert child.level == root.level + 1


def test_all_ids_unique():
    text = "A.\n\nB.\n\nC.\n\nD."
    chunks = HierarchicalChunker().chunk(text)
    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids))


def test_max_chunk_size_respected():
    chunker = HierarchicalChunker(max_chunk_size=20, overlap=0)
    text = "x" * 100
    chunks = chunker.chunk(text)
    for c in chunks[1:]:  # skip root
        assert c.char_count <= 20


def test_overlap_applied():
    chunker = HierarchicalChunker(max_chunk_size=10, overlap=3)
    text = "0123456789" * 3  # 30 chars, no structural boundaries
    chunks = chunker.chunk(text)
    leaves = [c for c in chunks if not c.children]
    assert len(leaves) > 1
    for i in range(1, len(leaves)):
        assert leaves[i].text[:3] == leaves[i - 1].text[-3:]


def test_output_is_json_serializable():
    text = "Section.\n\nPara one.\nPara two."
    chunks = HierarchicalChunker().chunk(text)
    result = json.dumps([c.to_dict() for c in chunks])
    assert isinstance(result, str)


def test_deeply_nested_doc():
    # 4 double-newline boundaries → 4 level-1 sections; 2 of them contain paragraphs
    text = "Sec A.\n\nPara A1.\nPara A2.\n\nSec B.\n\nPara B1.\nPara B2."
    chunks = HierarchicalChunker().chunk(text)
    root = chunks[0]
    assert len(root.children) == 4
    # "Para A1.\nPara A2." and "Para B1.\nPara B2." each split into 2 paragraphs
    multi_para = [sec for sec in root.children if len(sec.children) >= 2]
    assert len(multi_para) == 2
    # paragraph children of multi-para sections are at level 2
    para_leaves = [c for sec in multi_para for c in sec.children]
    assert all(c.level == 2 for c in para_leaves)
