"""Tests for the Chunk data model.

Verifies UUID generation, char_count computation, JSON serialization,
and proper isolation of instances.
"""

import json

from chunking_lib.models.chunk import Chunk


def test_char_count_computed():
    c = Chunk(text="hello world", level=0)
    assert c.char_count == 11


def test_id_is_auto_generated_uuid():
    import re
    c = Chunk(text="x", level=0)
    assert re.fullmatch(r"[0-9a-f-]{36}", c.id)


def test_ids_are_unique():
    a = Chunk(text="x", level=0)
    b = Chunk(text="x", level=0)
    assert a.id != b.id


def test_defaults():
    c = Chunk(text="x", level=1)
    assert c.parent_id is None
    assert c.metadata == {}
    assert c.children == []


def test_children_not_shared_across_instances():
    a = Chunk(text="a", level=0)
    b = Chunk(text="b", level=0)
    a.children.append(Chunk(text="child", level=1))
    assert b.children == []


def test_to_dict_is_json_serializable():
    parent = Chunk(text="parent", level=0)
    child = Chunk(text="child", level=1, parent_id=parent.id)
    parent.children.append(child)
    result = json.dumps(parent.to_dict())
    assert isinstance(result, str)


def test_to_dict_contains_expected_keys():
    c = Chunk(text="hello", level=0, metadata={"source": "test.txt"})
    d = c.to_dict()
    assert set(d.keys()) == {"id", "text", "level", "parent_id", "char_count", "metadata", "children"}
    assert d["char_count"] == 5
    assert d["metadata"] == {"source": "test.txt"}
