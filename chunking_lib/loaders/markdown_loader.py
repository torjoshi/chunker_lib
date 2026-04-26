"""Markdown document loader.

Converts Markdown to plain text by rendering to HTML via the markdown
package, then stripping tags with BeautifulSoup. Preserves readable
structure while removing all markup syntax.
"""

import markdown
from bs4 import BeautifulSoup

from chunking_lib.loaders.base import BaseLoader


class MarkdownLoader(BaseLoader):
    """Loader for .md Markdown documents.

    Converts Markdown to plain text via an HTML intermediate step,
    stripping all markup while preserving semantic content.
    """

    def load(self, path: str) -> str:
        """Load a Markdown file and return plain text.

        Args:
            path: Path to the .md file.

        Returns:
            Plain text extracted from the Markdown document.

        Raises:
            FileNotFoundError: If the file does not exist.
            UnicodeDecodeError: If the file is not valid UTF-8.
        """
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        html = markdown.markdown(raw)
        return BeautifulSoup(html, "html.parser").get_text(separator="\n")
