"""HTML document loader using BeautifulSoup.

Strips all HTML tags and extracts plain text. Script and style elements
are removed before extraction to avoid polluting output with code or
CSS declarations.
"""

from bs4 import BeautifulSoup

from chunking_lib.loaders.base import BaseLoader


class HtmlLoader(BaseLoader):
    """Loader for .html documents.

    Uses BeautifulSoup to strip HTML markup and return readable text.
    Script and style blocks are removed entirely before text extraction.
    """

    def load(self, path: str) -> str:
        """Load an HTML file and extract its text content.

        Args:
            path: Path to the .html file.

        Returns:
            Plain text extracted from the HTML document, with script
            and style content removed.

        Raises:
            FileNotFoundError: If the file does not exist.
            UnicodeDecodeError: If the file is not valid UTF-8.
        """
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator="\n")
