"""Per-level statistical analysis of chunk output.

Computes count, size distribution (min/max/mean/std dev), and orphan
detection for each level in a chunk tree. Used by the histogram module
and directly by callers that need raw stats.
"""

import statistics
from dataclasses import dataclass

from chunking_lib.models.chunk import Chunk


@dataclass
class LevelStats:
    """Statistics for all chunks at a single hierarchy level.

    Attributes:
        level: The hierarchy level these stats describe (0 = root).
        count: Number of chunks at this level.
        min_chars: Smallest chunk character count.
        max_chars: Largest chunk character count.
        mean_chars: Mean character count across chunks at this level.
        std_dev: Population standard deviation of character counts.
        orphan_count: Chunks whose parent_id is absent from the chunk list.
    """

    level: int
    count: int
    min_chars: int
    max_chars: int
    mean_chars: float
    std_dev: float
    orphan_count: int


def compute_stats(chunks: list[Chunk]) -> dict[int, LevelStats]:
    """Compute per-level statistics from a flat list of chunks.

    Orphans are non-root chunks (level > 0) whose parent_id is None or
    does not match any chunk id in the provided list.

    Args:
        chunks: Flat list of Chunk objects (as returned by a chunker).

    Returns:
        Mapping from level integer to LevelStats. Empty dict if chunks
        is empty.
    """
    if not chunks:
        return {}

    known_ids = {c.id for c in chunks}

    by_level: dict[int, list[Chunk]] = {}
    for chunk in chunks:
        by_level.setdefault(chunk.level, []).append(chunk)

    result: dict[int, LevelStats] = {}
    for level, level_chunks in sorted(by_level.items()):
        sizes = [c.char_count for c in level_chunks]
        orphans = [
            c
            for c in level_chunks
            if c.level > 0 and (c.parent_id is None or c.parent_id not in known_ids)
        ]
        result[level] = LevelStats(
            level=level,
            count=len(level_chunks),
            min_chars=min(sizes),
            max_chars=max(sizes),
            mean_chars=statistics.mean(sizes),
            std_dev=statistics.pstdev(sizes),
            orphan_count=len(orphans),
        )

    return result
