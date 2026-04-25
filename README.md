# Chunking Intelligence Library

A Python library for intelligent document chunking, analysis, and strategy recommendation. Split complex documents into hierarchical, structured chunks optimized for NLP, RAG, and analysis workflows.

## Features

- **Hierarchical Chunking** — Splits documents into multi-level chunk trees respecting structural boundaries (headings, paragraphs, sentences)
- **Multi-Format Support** — Load `.txt`, `.pdf`, `.md`, and `.html` documents out of the box
- **Extensible Architecture** — Plug in custom chunkers and loaders via clean abstract interfaces
- **JSON Serializable** — All chunk output is JSON-compatible for storage and APIs
- **Type-Safe** — Full type hints throughout; `dataclasses`-based models

## Installation

```bash
pip install chunking-lib
```

### Development Installation

Clone the repo and install with dev dependencies:

```bash
git clone https://github.com/yourusername/chunker_lib.git
cd chunker_lib
pip install -e ".[dev]"
```

## Quick Start

### Basic Hierarchical Chunking

```python
from chunking_lib.chunkers.hierarchical import HierarchicalChunker
from chunking_lib.loaders.text_loader import TextLoader

# Load a document
loader = TextLoader()
text = loader.load("path/to/document.txt")

# Chunk hierarchically
chunker = HierarchicalChunker(
    max_chunk_size=1000,
    overlap=100
)
chunks = chunker.chunk(text)

# Access the chunk tree
for chunk in chunks:
    print(f"Level {chunk.level}: {chunk.text[:50]}...")
    print(f"  ID: {chunk.id}")
    print(f"  Children: {len(chunk.children)}")
```

### Working with Chunks

```python
from chunking_lib.models.chunk import Chunk

# Inspect chunk properties
chunk = chunks[0]
print(f"Character count: {chunk.char_count}")
print(f"Metadata: {chunk.metadata}")

# Serialize to JSON
chunk_dict = chunk.to_dict()
print(chunk_dict)
```

## Architecture

### Three-Phase Design

The library is built incrementally across three phases, each building on the last:

| Phase | Feature | Status |
|-------|---------|--------|
| **1** | Hierarchical chunking core | 🚧 In Progress |
| **2** | Statistical analysis & histograms | 📋 Planned |
| **3** | Recommendation engine | 📋 Planned |

### Module Structure

```
chunking_lib/
├── loaders/          # Document normalization (.txt, .pdf, .md, .html)
├── chunkers/         # Chunking strategies (hierarchical, future strategies)
├── models/           # Core data model (Chunk dataclass)
├── analysis/         # Statistics and histograms (Phase 2)
├── recommender/      # Strategy registry and recommendation engine (Phase 3)
└── utils/            # Helpers (JSON serialization)
```

### Core Data Model

```python
@dataclass
class Chunk:
    text: str                    # Chunk content
    level: int                   # 0 = root (full doc), 1+ = subdivisions
    id: str                      # UUID, auto-generated
    parent_id: str | None        # Reference to parent chunk
    metadata: dict               # Extensible metadata (source, page, heading, etc.)
    children: list[Chunk]        # Child chunks
    char_count: int              # Auto-computed from text length
```

## Development

### Commands

```bash
# Run all tests
pytest

# Run a specific test
pytest tests/chunkers/test_hierarchical.py::test_name

# Lint code
ruff check chunking_lib/

# Auto-fix lint issues
ruff check --fix chunking_lib/

# Format code
ruff format chunking_lib/
```

### Code Style

- **Linter**: `ruff` (configured in `pyproject.toml`)
- **Line length**: 88 characters
- **Python**: 3.11+
- **Imports**: Must follow `[E, F, I]` rules (errors, pyflakes, isort)

### Adding a New Loader

1. Extend `loaders/base.py`:

```python
from chunking_lib.loaders.base import BaseLoader

class CustomLoader(BaseLoader):
    def load(self, path: str) -> str:
        # Implement file reading
        pass
```

2. Add tests in `tests/loaders/test_custom_loader.py`

### Adding a New Chunker

1. Extend `chunkers/base.py`:

```python
from chunking_lib.chunkers.base import BaseChunker
from chunking_lib.models.chunk import Chunk

class CustomChunker(BaseChunker):
    def chunk(self, text: str) -> list[Chunk]:
        # Implement chunking logic
        pass
```

2. Add tests in `tests/chunkers/test_custom_chunker.py`

## Testing

The project uses `pytest` with test files mirroring the source structure:

```
tests/
├── chunkers/
│   └── test_hierarchical.py
├── loaders/
│   └── test_text_loader.py
├── models/
│   └── test_chunk.py
└── conftest.py
```

Run the full test suite:

```bash
pytest
```

## CI/CD

GitHub Actions automatically:
- Lints with `ruff` on every push and PR
- Runs tests with `pytest`
- Checks Python 3.11 compatibility

See `.github/workflows/ci.yml` for details.

## Project Status

**Phase 1** is currently in development. Core components include:

- ✅ Base abstractions (loaders, chunkers)
- ✅ Chunk data model
- ✅ Text loader
- ✅ Hierarchical chunker (partial)
- 🚧 PDF, Markdown, HTML loaders (in progress)
- ⏳ Comprehensive test suite
- ⏳ Analysis module (Phase 2)
- ⏳ Recommender engine (Phase 3)

See [SPEC.md](SPEC.md) for the full roadmap and acceptance criteria.

## Tech Stack

- **Language**: Python 3.11+
- **Testing**: `pytest`
- **Linting**: `ruff`
- **Document parsing**: `pypdf`, `markdown`, `beautifulsoup4`
- **CLI output**: `rich`
- **Packaging**: `pyproject.toml`

## Contributing

Contributions welcome! Please:

1. Fork the repo
2. Create a feature branch
3. Write tests for new code
4. Run `ruff check --fix` before committing
5. Submit a pull request

## License

MIT (or your chosen license)

## Questions?

See [CLAUDE.md](CLAUDE.md) for developer guidance and [SPEC.md](SPEC.md) for detailed requirements.
