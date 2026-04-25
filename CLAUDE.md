# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

A Python library for document chunking, analysis, and strategy recommendation.
Phase 1 implements hierarchical chunking. See SPEC.md for the full roadmap and acceptance criteria.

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

## Phase status

- [ ] Phase 1 — hierarchical chunking core
- [ ] Phase 2 — histogram and analysis
- [ ] Phase 3 — recommendation engine

## Open questions (resolve before Phase 2)

- Store token count in `Chunk` in addition to `char_count`?
- Histogram output: return data only, or also save to a file path?
- `pydantic` vs `dataclasses` for stricter validation?
