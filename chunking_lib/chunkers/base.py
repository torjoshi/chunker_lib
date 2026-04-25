from abc import ABC, abstractmethod

from chunking_lib.models.chunk import Chunk


class BaseChunker(ABC):
    @abstractmethod
    def chunk(self, text: str) -> list[Chunk]: ...
