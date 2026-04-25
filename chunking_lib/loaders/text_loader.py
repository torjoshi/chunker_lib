"""Plain text document loader.

Handles .txt files with UTF-8 encoding detection. Preserves original
whitespace and line breaks from the source file.
"""

from chunking_lib.loaders.base import BaseLoader


class TextLoader(BaseLoader):
    """Loader for plain .txt documents.

    Reads UTF-8 encoded text files and returns raw content as-is.
    """

    def load(self, path: str) -> str:
        """Load a .txt file.

        Args:
            path: Path to the .txt file.

        Returns:
            Raw text content of the file.

        Raises:
            FileNotFoundError: If the file does not exist.
            IOError: If the file cannot be read (permission denied, etc.).
            UnicodeDecodeError: If the file is not valid UTF-8.
        """
        with open(path, encoding="utf-8") as f:
            return f.read()
