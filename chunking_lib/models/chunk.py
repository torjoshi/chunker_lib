"""Core Chunk data model for document hierarchies.

Chunks represent segments of a document arranged in a tree hierarchy.
Each chunk has a unique UUID, text content, hierarchical level, parent
reference, and optional metadata. Used throughout the library as the
standard unit of document decomposition.
"""

from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field


@dataclass
class Chunk:
    """A segment of a document in a hierarchical tree.

    Chunks form the core data model of the library. They are arranged in
    parent-child trees, preserving document structure from hierarchical
    chunking. All fields are JSON-serializable for API and storage use.

    Attributes:
        text: Content of the chunk.
        level: Depth in hierarchy (0 = root/full document).
        id: Unique identifier (UUID string, auto-generated).
        parent_id: UUID of parent chunk (None for root).
        metadata: Extensible dict for loader/chunker annotations
            (source file, page, heading, etc.).
        children: List of child chunks (populated by chunkers).
        char_count: Character count of text (auto-computed).
    """

    text: str
    level: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    parent_id: str | None = None
    metadata: dict = field(default_factory=dict)
    children: list[Chunk] = field(default_factory=list)
    char_count: int = field(init=False)

    def __post_init__(self) -> None:
        """Auto-compute character count after initialization."""
        self.char_count = len(self.text)

    def to_dict(self) -> dict:
        """Convert chunk to a JSON-serializable dictionary.

        Returns:
            Dictionary with all chunk fields (including children recursively).
            Safe to pass to json.dumps().
        """
        return dataclasses.asdict(self)
