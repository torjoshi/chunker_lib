"""PDF document loader using pypdf.

Extracts plain text from PDF documents page by page. Pages with no
extractable text (e.g. image-only scans) contribute empty strings and
are joined with newlines to preserve page boundaries.
"""

from pypdf import PdfReader

from chunking_lib.loaders.base import BaseLoader


class PdfLoader(BaseLoader):
    """Loader for PDF documents.

    Extracts text from all pages using pypdf. Image-only pages that yield
    no extractable text are included as empty strings so page count is
    preserved in the output.
    """

    def load(self, path: str) -> str:
        """Load a PDF file and extract its text content.

        Args:
            path: Path to the PDF file.

        Returns:
            Text extracted from all pages joined with newlines.

        Raises:
            FileNotFoundError: If the file does not exist.
            pypdf.errors.PdfReadError: If the file is not a valid PDF.
        """
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
