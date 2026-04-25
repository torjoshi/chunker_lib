"""Hierarchical document chunking respecting structural boundaries.

Implements Phase 1 chunking strategy that recursively splits documents
into multi-level chunk trees based on structural boundaries (sections,
paragraphs, sentences). Used to produce semantically meaningful chunks
suitable for RAG and analysis workflows.
"""

from __future__ import annotations

import re

from chunking_lib.chunkers.base import BaseChunker
from chunking_lib.models.chunk import Chunk

_SPLITTERS: dict[str, re.Pattern[str]] = {
    "section": re.compile(r"\n\n+"),
    "paragraph": re.compile(r"\n"),
    "sentence": re.compile(r"(?<=[.!?])\s+"),
}


class HierarchicalChunker(BaseChunker):
    """Hierarchical document chunker respecting document structure.

    Splits documents into multi-level chunk trees based on structural
    boundaries (headings, paragraphs, sentences). Provides configurable
    chunk size limits and overlap to balance granularity with context.
    """
    def __init__(
        self,
        max_chunk_size: int = 1000,
        overlap: int = 100,
        levels: list[str] | None = None,
    ) -> None:
        """Initialize the hierarchical chunker.

        Args:
            max_chunk_size: Target maximum characters per chunk (default 1000).
            overlap: Characters of overlap between adjacent chunks (default 100).
                Capped at max_chunk_size // 2 to ensure overlap is reasonable.
            levels: List of splitting levels in priority order. Default:
                ["section", "paragraph", "sentence"].
        """
        self.max_chunk_size = max_chunk_size
        self.overlap = min(overlap, max_chunk_size // 2)
        self.levels = (
            levels if levels is not None else ["section", "paragraph", "sentence"]
        )

    def chunk(self, text: str) -> list[Chunk]:
        """Split text into a hierarchical tree of chunks.

        Args:
            text: Raw document text to chunk.

        Returns:
            A list containing the root-level Chunk and all descendants.
            Access the hierarchy via chunk.children.
        """
        root = Chunk(text=text, level=0)
        all_chunks: list[Chunk] = [root]
        self._split_chunk(root, level_index=0, all_chunks=all_chunks)
        return all_chunks

    def _split_chunk(
        self, parent: Chunk, level_index: int, all_chunks: list[Chunk]
    ) -> None:
        """Recursively split a chunk using hierarchy of structural boundaries.

        Args:
            parent: Chunk to split into children.
            level_index: Current position in self.levels hierarchy.
            all_chunks: Accumulator list of all chunks created.
        """
        if not parent.text.strip():
            return

        if level_index >= len(self.levels):
            # Last resort: size-based split for oversized leaf nodes
            if parent.char_count > self.max_chunk_size:
                for part in self._split_with_max_size(parent.text):
                    child = Chunk(
                        text=part, level=parent.level + 1, parent_id=parent.id
                    )
                    parent.children.append(child)
                    all_chunks.append(child)
            return

        level_name = self.levels[level_index]
        raw_parts = self._split_by_level(parent.text, level_name)

        parts: list[str] = []
        for raw in raw_parts:
            if len(raw) > self.max_chunk_size:
                parts.extend(self._split_with_max_size(raw))
            else:
                parts.append(raw)

        # No meaningful split at this level — try the next one
        if len(parts) <= 1:
            self._split_chunk(parent, level_index + 1, all_chunks)
            return

        for part in parts:
            child = Chunk(text=part, level=parent.level + 1, parent_id=parent.id)
            parent.children.append(child)
            all_chunks.append(child)
            self._split_chunk(child, level_index + 1, all_chunks)

    def _split_by_level(self, text: str, level_name: str) -> list[str]:
        """Split text at a specific structural level.

        Args:
            text: Text to split.
            level_name: Level name (e.g., "section", "paragraph", "sentence").

        Returns:
            List of text parts split at the given level, stripped and filtered.
        """
        pattern = _SPLITTERS.get(level_name)
        if pattern is None:
            return [text]
        return [p.strip() for p in pattern.split(text) if p.strip()]

    def _split_with_max_size(self, text: str) -> list[str]:
        """Split text into fixed-size chunks with optional overlap.

        Used as a fallback when no structural boundaries exist and text
        exceeds max_chunk_size.

        Args:
            text: Text to split.

        Returns:
            List of fixed-size text chunks with configured overlap.
        """
        step = max(1, self.max_chunk_size - self.overlap)
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = min(start + self.max_chunk_size, len(text))
            chunks.append(text[start:end])
            if end == len(text):
                break
            start += step
        return chunks
