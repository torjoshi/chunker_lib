"""Base class for document loaders.

All custom loaders must extend this abstract base class and implement
the load() method. This enables a plugin architecture where new document
formats (PDF, HTML, JSON, etc.) can be added without modifying the core.
"""

from abc import ABC, abstractmethod


class BaseLoader(ABC):
    """Abstract base class for all document loaders.

    Subclasses must implement the load() method to normalize raw documents
    into plain text suitable for chunking.
    """

    @abstractmethod
    def load(self, path: str) -> str:
        """Load and normalize a document from disk.

        Args:
            path: File path to the document.

        Returns:
            Plain text content of the document.

        Raises:
            FileNotFoundError: If the file does not exist.
            IOError: If the file cannot be read.
        """
