"""Document loaders for normalizing raw files into plain text.

All loaders extend BaseLoader and implement the load() method. Supported:
.txt, .pdf (via pypdf), .md (via markdown), .html (via beautifulsoup4).
"""
