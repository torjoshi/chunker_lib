"""Base class for document chunking strategies.

All custom chunkers must extend this abstract base class and implement
the chunk() method. This enables a plugin architecture where new chunking
strategies can be added without modifying the core library.
"""

from abc import ABC, abstractmethod

from chunking_lib.models.chunk import Chunk


class BaseChunker(ABC):
    """Abstract base class for all chunking strategies.

    Subclasses must implement the chunk() method to split documents into
    hierarchical tree structures of Chunk objects.
    """

    @abstractmethod
    def chunk(self, text: str) -> list[Chunk]:
        """Split text into a hierarchical tree of chunks.

        Args:
            text: Raw document text to chunk.

        Returns:
            A list of root-level Chunk objects. Child chunks are accessible
            via the children attribute of each Chunk.
        """
