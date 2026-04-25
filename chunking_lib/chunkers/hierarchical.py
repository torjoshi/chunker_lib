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
    def __init__(
        self,
        max_chunk_size: int = 1000,
        overlap: int = 100,
        levels: list[str] | None = None,
    ) -> None:
        self.max_chunk_size = max_chunk_size
        self.overlap = min(overlap, max_chunk_size // 2)
        self.levels = (
            levels if levels is not None else ["section", "paragraph", "sentence"]
        )

    def chunk(self, text: str) -> list[Chunk]:
        root = Chunk(text=text, level=0)
        all_chunks: list[Chunk] = [root]
        self._split_chunk(root, level_index=0, all_chunks=all_chunks)
        return all_chunks

    def _split_chunk(
        self, parent: Chunk, level_index: int, all_chunks: list[Chunk]
    ) -> None:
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
        pattern = _SPLITTERS.get(level_name)
        if pattern is None:
            return [text]
        return [p.strip() for p in pattern.split(text) if p.strip()]

    def _split_with_max_size(self, text: str) -> list[str]:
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
