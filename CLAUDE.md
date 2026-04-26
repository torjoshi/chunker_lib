# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

A Python library for document chunking, analysis, and strategy recommendation.
Phases 1 and 2 are complete (hierarchical chunking, stats, and histograms). Phase 3 (recommendation engine) is next. See SPEC.md for the full roadmap and acceptance criteria.

## Stack

- Python 3.11+
- `pytest` for all tests
- `ruff` for linting and formatting (run before committing)
- `pyproject.toml` for packaging (no setup.py)
- `dataclasses` for models — `pydantic` is an open question, resolve before Phase 2

## Commands

```bash
# Run all tests
pytest

# Run a single test
pytest tests/path/test_file.py::test_name

# Lint
ruff check chunking_lib/

# Auto-fix lint issues
ruff check --fix chunking_lib/

# Format
ruff format chunking_lib/

# Run a quick example
python examples/basic_usage.py
```

## Architecture

Three-phase design — each phase builds on the last:

1. **Chunkers** (`chunkers/`) split documents into `Chunk` trees. All chunkers extend `chunkers/base.py`. `HierarchicalChunker` is the Phase 1 implementation.
2. **Loaders** (`loaders/`) normalize raw documents into text. All loaders extend `loaders/base.py`. Supported: `.txt`, `.pdf` (pypdf), `.md`, `.html` (beautifulsoup4).
3. **Analysis** (`analysis/`) computes stats and histograms over chunker output (Phase 2).
4. **Recommender** (`recommender/`) uses a plugin-style registry to rank strategies per document (Phase 3).

### Core model

`Chunk` in `chunking_lib/models/chunk.py`:
- `id` (UUID via `uuid.uuid4()`), `text`, `level` (int, 0 = document root), `parent_id`, `char_count`, `metadata` (dict), `children`
- Output must always be JSON-serializable

## Key conventions

- All chunkers extend `chunkers/base.py` — never implement standalone
- All loaders extend `loaders/base.py`
- Tests mirror source structure under `tests/`

## Coding Standards

### Type Hints

**Requirement:** All functions, methods, and class attributes must have type hints.

```python
# ✓ Good
def chunk(self, text: str) -> list[Chunk]:
    pass

def process_metadata(self, data: dict[str, Any]) -> None:
    pass

class HierarchicalChunker(BaseChunker):
    max_chunk_size: int
    overlap: int

# ✗ Bad
def chunk(self, text):  # Missing return type
    pass

def process(data):  # Missing all hints
    pass
```

**Style guide:**
- Use `str | None` instead of `Optional[str]` (Python 3.11+)
- Use `list[T]` instead of `List[T]`
- Use `dict[K, V]` instead of `Dict[K, V]`
- For complex types, import from `typing`: `from typing import Any, Callable`
- Avoid `Any` unless absolutely necessary; prefer specific types

### Docstrings

**Requirement:** Every function, method, and class must have a docstring. No exceptions.

**Format:** Google-style docstrings at module, class, and function level.

```python
def chunk(self, text: str) -> list[Chunk]:
    """Split text into a hierarchical tree of chunks.

    Respects structural boundaries (paragraphs, sentences) to produce
    semantically meaningful chunks suitable for RAG and analysis.

    Args:
        text: Raw document text to chunk.

    Returns:
        A list of root-level Chunk objects. Access children via chunk.children.

    Raises:
        ValueError: If text is empty.
    """
    if not text:
        raise ValueError("Cannot chunk empty text")
    ...
```

**Module-level example:**
```python
"""Text loader for .txt documents.

Handles plain text files with optional UTF-8 encoding detection.
Preserves original whitespace and line breaks.
"""
```

**Class-level example:**
```python
class HierarchicalChunker(BaseChunker):
    """Hierarchical document chunker respecting document structure.

    Splits documents into multi-level chunk trees based on structural
    boundaries (headings, paragraphs, sentences). Used as the Phase 1
    core chunking strategy.

    Attributes:
        max_chunk_size: Target maximum characters per chunk (default 1000).
        overlap: Characters of overlap between adjacent chunks (default 100).
    """
```

### Error Handling

**Rule:** Never use bare `except:`. Always specify exception types.

```python
# ✓ Good
try:
    data = json.loads(raw_text)
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON: {e}")
    raise ValueError(f"Failed to parse JSON from {file_path}") from e

# ✗ Bad
try:
    data = json.loads(raw_text)
except:  # Catches KeyboardInterrupt, SystemExit, etc.
    pass
```

**Pattern:**
- Catch specific exceptions (not `Exception`)
- Log before re-raising
- Use exception chaining (`raise X from Y`) to preserve context
- Return `None` or empty collection on expected errors (loaders)
- Raise on programming errors (bad chunker config)

### Import Organization

**Order:**
1. Standard library
2. Third-party packages
3. Local imports

**Style:**
```python
import json
from dataclasses import dataclass
from typing import Any

import beautifulsoup4
from pypdf import PdfReader

from chunking_lib.models.chunk import Chunk
from chunking_lib.loaders.base import BaseLoader
```

- One import per line (except `from X import a, b, c` if tightly related)
- Sort alphabetically within each group
- `ruff` auto-formats; run `ruff check --fix` before committing

### Abstract Base Classes

**Pattern:** All custom loaders and chunkers must extend base classes.

```python
# ✓ Good
class PdfLoader(BaseLoader):
    def load(self, path: str) -> str:
        # Implementation
        pass

# ✗ Bad
class PdfLoader:
    def load(self, path: str) -> str:
        # Breaks the plugin architecture
        pass
```

**Checklist:**
- Extend `BaseLoader` (from `loaders/base.py`)
- Extend `BaseChunker` (from `chunkers/base.py`)
- Implement all `@abstractmethod` methods
- Add docstrings explaining your implementation
- Add tests mirroring source structure

### Line Length & Formatting

- **Line length:** 88 characters maximum (ruff enforces `--line-length 88`)
- **Format command:** `ruff format chunking_lib/`
- **No manual formatting debates:** ruff is source of truth

### Code Layout

**Standard module layout with header requirements:**

```python
"""Module-level docstring with brief purpose and key exports.

Longer explanation of the module's responsibility, main classes/functions,
and any important behavior or conventions.
"""

# Imports (organized: stdlib → third-party → local)
import json
from dataclasses import dataclass
from typing import Any

from chunking_lib.models.chunk import Chunk

# Constants
MAX_CHUNK_SIZE = 1000

# Functions and classes
def helper_function() -> str:
    """Helper docstring."""
    pass


class MyClass:
    """Class docstring."""

    def __init__(self):
        """Initialize."""
        pass

    def method(self) -> None:
        """Method docstring."""
        pass
```

**Module docstring requirements:**
- ✅ One-line summary first (what the module does)
- ✅ Blank line, then longer explanation
- ✅ Mention key classes or functions it exports
- ✅ Describe main responsibility/behavior
- ✅ Optional: example usage for complex modules

**Module header checklist:**
- Module docstring (required)
- Organized imports (stdlib → third-party → local)
- Constants (UPPER_SNAKE_CASE)
- Functions and classes with docstrings

### Testing Patterns

**Filename:** `tests/{module}/test_{name}.py` mirrors `chunking_lib/{module}/{name}.py`

**Test function naming:** `test_<what>_<expected_behavior>`

```python
# Good names
def test_char_count_computed():
    pass

def test_ids_are_unique():
    pass

def test_children_not_shared_across_instances():
    pass

def test_empty_text_raises_value_error():
    pass

# Bad names
def test_chunk():  # Too vague
    pass

def test_1():  # Not descriptive
    pass
```

**Arrange-Act-Assert pattern:**

```python
def test_hierarchical_chunker_respects_max_size():
    # Arrange
    chunker = HierarchicalChunker(max_chunk_size=500)
    text = "x" * 1000  # 1000 characters

    # Act
    chunks = chunker.chunk(text)

    # Assert
    assert all(chunk.char_count <= 500 for chunk in chunks)
```

**Coverage expectations:**
- New features: ≥ 80% code coverage
- Bug fixes: test that reproduces bug, then verify fix
- Core models: ≥ 90% coverage (high-risk code)

### Naming Conventions

| Item | Convention | Example |
|------|-----------|---------|
| Classes | `PascalCase` | `HierarchicalChunker` |
| Functions | `snake_case` | `load_document()` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_CHUNK_SIZE` |
| Modules | `snake_case` | `hierarchical.py` |
| Private methods | `_leading_underscore` | `_split_by_sentences()` |
| Protected methods | `_leading_underscore` | `_normalize_text()` |

### Comments

- **Use docstrings, not comments**, for what code does
- Comments explain **why**, not **what**
- Avoid inline comments; refactor for clarity instead

```python
# ✓ Good
# Remove duplicate IDs in case of concurrent chunk creation
unique_ids = set(chunk.id for chunk in chunks)

# ✗ Bad
# Loop through chunks
for chunk in chunks:  # This is obvious from the code
    pass
```

## Phase status

- [x] Phase 1 — hierarchical chunking core
- [x] Phase 2 — histogram and analysis
- [ ] Phase 3 — recommendation engine

## Open questions (resolve before Phase 2)

- Store token count in `Chunk` in addition to `char_count`?
- Histogram output: return data only, or also save to a file path?
- `pydantic` vs `dataclasses` for stricter validation?
