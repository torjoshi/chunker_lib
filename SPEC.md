# Chunking Intelligence Library — Project Spec

## Overview

A Python library for intelligent document chunking, analysis, and strategy recommendation.
The initial implementation focuses on hierarchical chunking, with a phased roadmap to add
statistical analysis (histograms), cross-strategy comparison, and an automated recommendation engine.

---

## Goals

- Implement a clean, extensible hierarchical chunking algorithm for multi-format documents
- Expose chunk-level statistics and histogram analysis for evaluating output quality
- Build a strategy registry to plug in additional chunking approaches over time
- Develop a heuristic-based recommendation engine that suggests optimal strategies per document
- All code version-controlled on GitHub from day one

---

## Non-Goals (for now)

- No REST API or web interface — pure Python library / SDK
- No vector embedding or retrieval (out of scope)
- No model training — recommendation is heuristic, not ML-based (yet)
- No UI dashboard

---

## Tech Stack

| Layer | Choice | Rationale |
|---|---|---|
| Language | Python 3.11+ | Comfort zone; strong NLP ecosystem |
| Document parsing | `pypdf`, `python-markdown`, `beautifulsoup4` | Lightweight, no heavy deps |
| Data model | `dataclasses` or `pydantic` | Clean models, optional validation |
| Analysis / histograms | `matplotlib` or `rich` (terminal) | Start simple, upgrade later |
| Testing | `pytest` | Standard, integrates with CI |
| Packaging | `pyproject.toml` (no setup.py) | Modern Python packaging |
| Version control | GitHub | Per requirement |
| CI | GitHub Actions | Lint + test on push |

---

## Architecture

### Module Layout

```
chunking_lib/
├── __init__.py
├── loaders/
│   ├── __init__.py
│   ├── base.py          # Abstract loader interface
│   ├── text_loader.py   # .txt
│   ├── pdf_loader.py    # .pdf via pypdf
│   ├── markdown_loader.py
│   └── html_loader.py
├── chunkers/
│   ├── __init__.py
│   ├── base.py          # Abstract chunker interface
│   └── hierarchical.py  # Phase 1 implementation
├── models/
│   └── chunk.py         # Chunk dataclass (id, text, level, parent_id, metadata)
├── analysis/
│   ├── __init__.py
│   ├── stats.py         # Chunk count, size distribution, depth metrics
│   └── histogram.py     # Histogram builder (Phase 2)
├── recommender/
│   ├── __init__.py
│   ├── registry.py      # Strategy registry (Phase 3)
│   └── engine.py        # Heuristic scorer and ranker
└── utils/
    └── io.py            # JSON serialization helpers
```

### Core Data Model

```python
@dataclass
class Chunk:
    id: str                        # UUID
    text: str                      # Chunk content
    level: int                     # 0 = document, 1 = section, 2 = paragraph, etc.
    parent_id: str | None          # Parent chunk ID (None for root)
    char_count: int                # Length of text
    metadata: dict                 # Source file, page, heading, etc.
    children: list["Chunk"]        # Child chunks (populated by hierarchical chunker)
```

---

## Phase 1 — Hierarchical Chunking Core

### Objective
Implement a hierarchical chunker that splits documents into a tree of chunks
respecting structural boundaries (headings, paragraphs, sentences).

### Key Behaviors
- Accept raw text or a loaded document object
- Chunk at multiple levels: document → section → paragraph → sentence
- Respect configurable `max_chunk_size` (in characters) per level
- Return a list of `Chunk` objects with parent/child relationships intact
- Support overlap parameter (character overlap between sibling chunks)

### Configuration
```python
HierarchicalChunker(
    max_chunk_size: int = 1000,
    overlap: int = 100,
    levels: list[str] = ["section", "paragraph", "sentence"]
)
```

### Acceptance Criteria
- [ ] Chunks a plain text file into a correct parent/child tree
- [ ] Respects `max_chunk_size` at each level
- [ ] Handles PDF, Markdown, and HTML via loader abstraction
- [ ] All chunk IDs are unique UUIDs
- [ ] Output serializes to JSON without errors
- [ ] Unit tests cover: empty doc, single-paragraph doc, deeply nested doc

---

## Phase 2 — Histogram and Analysis ✅ Complete (2026-04-26)

### Objective
Provide statistical insight into chunking output to evaluate quality and tune parameters.

### Metrics to Compute
- Total chunk count (by level)
- Chunk size distribution (min, max, mean, std dev)
- Depth distribution (how many chunks at each level)
- Overlap ratio (actual vs configured)
- Orphan detection (chunks with no parent when one is expected)

### Histogram Output
- Terminal-based histogram via `rich` (default, no dependency on display)
- Optional `matplotlib` PNG export
- JSON export of raw stats for downstream use

### Acceptance Criteria
- [x] Stats computed correctly for all levels
- [x] Histogram renders in terminal without errors
- [x] Works with output from Phase 1 chunker

### Delivered
- `analysis/stats.py` — `compute_stats()` returns per-level `LevelStats` (count, min, max, mean, std dev, orphan count)
- `analysis/histogram.py` — `render_terminal()` (rich table), `render_png()` (matplotlib, optional dep), `to_json()` (raw dict)

---

## Phase 3 — Recommendation Engine

### Objective
Given a document, recommend which chunking strategy and configuration will likely produce
the best results, based on document characteristics.

### Strategy Registry
Plugin-style: each strategy registers its name, description, and a callable.

```python
registry.register("hierarchical", HierarchicalChunker)
registry.register("fixed_size", FixedSizeChunker)   # future
registry.register("semantic", SemanticChunker)       # future
```

### Recommendation Heuristics (v1)
- **Short documents** (< 2000 chars) → fixed-size chunking likely sufficient
- **Structured documents** (detected headings) → hierarchical preferred
- **Long, unstructured** → semantic (if available) else hierarchical with small overlap
- **PDFs with tables** → flag as complex, recommend manual review

### Output
```python
[
  {"strategy": "hierarchical", "score": 0.87, "rationale": "Headings detected; structure preserved"},
  {"strategy": "fixed_size",   "score": 0.52, "rationale": "Simple fallback; loses section context"},
]
```

### Acceptance Criteria
- [ ] Recommendations produced for at least 2 registered strategies
- [ ] Each recommendation includes a human-readable rationale
- [ ] Scores are normalized 0–1
- [ ] Works on all supported document types

---

## GitHub Setup

### Repository Structure
```
chunking-lib/
├── chunking_lib/        # Library source
├── tests/               # pytest test suite
├── examples/            # Jupyter notebooks or .py scripts
├── CLAUDE.md            # Claude Code project memory
├── SPEC.md              # This file
├── README.md
├── pyproject.toml
└── .github/
    └── workflows/
        └── ci.yml       # Lint + test on push
```

### Branching Strategy
- `main` — stable, always passing CI
- `dev` — integration branch
- Feature branches: `feat/<name>`, e.g. `feat/hierarchical-chunker`
- Always branch before asking Claude Code to implement a feature

### CI (GitHub Actions)
- Run `pytest` on push to any branch
- Run `ruff` linter
- Python 3.11 only for now

---

## Development Order (Recommended)

1. `pyproject.toml` + GitHub repo + CI skeleton
2. `Chunk` dataclass and base loader/chunker interfaces
3. `TextLoader` + `HierarchicalChunker` (Phase 1 MVP)
4. Unit tests for Phase 1
5. PDF, Markdown, HTML loaders
6. `stats.py` + terminal histogram (Phase 2)
7. Strategy registry + recommendation engine (Phase 3)

---

## Open Questions

- Should chunks store token count (for LLM context budgeting) in addition to char count?
- ~~Should the histogram module support saving to a file path or only return data?~~ **Resolved:** All three modes implemented — terminal, PNG file, and JSON dict.
- Is `pydantic` preferred over `dataclasses` for stricter validation? — _Deferred to Phase 3._
