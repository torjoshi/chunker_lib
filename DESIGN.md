# Design & Architecture Decisions

This document explains the "why" behind key architectural choices in the Chunking Intelligence Library. It's a reference for contributors and a record of decision rationale.

---

## 1. Hierarchical Chunk Trees (Not Flat Lists)

### Decision
Chunks are organized in a **tree structure** with parent-child relationships, not a flat list.

### Rationale
- **Preserve document structure** — Respects heading hierarchies, nested sections, and logical boundaries
- **Enable multi-level reasoning** — Downstream systems (RAG, analysis) can operate at appropriate granularity (document → section → paragraph → sentence)
- **Better context windows** — Include parent/sibling chunks for context without flattening structure
- **Natural for hierarchical chunking** — Core Phase 1 algorithm operates on nested boundaries

### Tradeoff
- Slightly more complex traversal than flat lists
- Requires careful null-checking of `parent_id`
- **But:** Gains outweigh complexity for document understanding tasks

### Implementation
```python
@dataclass
class Chunk:
    parent_id: str | None  # Link to parent (None for root)
    children: list[Chunk]  # Child chunks
    level: int             # Depth in hierarchy (0 = root)
```

---

## 2. UUID-Based Chunk IDs (Not Sequential)

### Decision
Chunk IDs are **UUIDs generated at instantiation**, not sequential integers assigned by the chunker.

### Rationale
- **Distributed-friendly** — IDs remain unique across systems without coordination
- **Deduplication-safe** — Same content always produces same ID (if we add content hashing later)
- **No sequence dependency** — Chunks can be created, deleted, re-created without ID collisions
- **JSON serialization** — UUIDs are strings, trivial to serialize

### Tradeoff
- Longer IDs (36 chars) vs sequential integers (1-10 chars)
- Slightly slower to parse
- **But:** Tradeoff worth it for uniqueness guarantees and simplicity

### Implementation
```python
from uuid import uuid4

id: str = field(default_factory=lambda: str(uuid4()))
```

---

## 3. Dataclasses (Not Pydantic)

### Decision
**Use `dataclasses`** for the `Chunk` model, with `pydantic` deferred to Phase 2.

### Rationale
- **Zero runtime dependencies** — `dataclasses` is stdlib (Python 3.7+)
- **Simpler API** — Easier to teach; less magic for newcomers
- **Sufficient for Phase 1** — We don't need runtime validation yet
- **Deferred decision point** — Resolve in Phase 2 when analysis demands stricter typing
- **Lower cognitive load** — Plain Python, no framework conventions to learn

### Tradeoff
- No automatic validation (but can add `@dataclass` post_init checks)
- No schema generation (fine for now; can add later)
- Manual `__init__` if we need more control
- **But:** Simplicity wins for Phase 1; validation is a Phase 2 concern

### Reconsidering in Phase 2?
If we need:
- Type coercion (e.g., `level: int` from string input)
- Validation rules (e.g., `level >= 0`)
- Schema export (for API docs)
- Config serialization

**Then:** Migrate to `pydantic` v2 (which has a dataclass mode).

### Implementation
```python
from dataclasses import dataclass, field

@dataclass
class Chunk:
    text: str
    level: int
    id: str = field(default_factory=lambda: str(uuid4()))
    char_count: int = field(init=False)

    def __post_init__(self) -> None:
        self.char_count = len(self.text)
```

---

## 4. Abstract Base Classes for Extensibility

### Decision
All **loaders and chunkers extend abstract base classes** (`BaseLoader`, `BaseChunker`).

### Rationale
- **Plugin architecture** — New loaders/chunkers drop in without modifying core code
- **Clear contracts** — Subclasses know exactly what to implement
- **Testability** — Can mock and test against interfaces
- **Future registry** — Phase 3 recommender will iterate over registered strategies

### Example: Custom Loader
```python
from chunking_lib.loaders.base import BaseLoader

class CustomLoader(BaseLoader):
    def load(self, path: str) -> str:
        # Your implementation
        pass
```

### Future Phase 3 Pattern
```python
class RecommenderRegistry:
    def __init__(self):
        self.chunkers = {}  # Discover all BaseChunker subclasses

    def register(self, name: str, chunker_class):
        self.chunkers[name] = chunker_class

    def recommend(self, document: str) -> str:
        # Score and rank all registered chunkers
        pass
```

---

## 5. JSON Serialization First

### Decision
All models (especially `Chunk`) must be **JSON-serializable without custom encoders**.

### Rationale
- **API-ready** — Can return chunks directly from REST endpoints (Phase 2+)
- **Storage-agnostic** — Works with any JSON DB, file, or message queue
- **No surprises** — `json.dumps(chunk.to_dict())` just works
- **Interoperability** — Other languages/services can consume chunks easily

### Implementation Constraints
- All field types must be JSON-serializable (str, int, list, dict, None)
- No custom objects, dates, or complex types in chunks
- `Chunk.to_dict()` uses `dataclasses.asdict()` (guaranteed safe)

### Bad
```python
@dataclass
class Chunk:
    created_at: datetime  # ❌ Not JSON-serializable
    metadata: SomeObject  # ❌ Custom object
```

### Good
```python
@dataclass
class Chunk:
    created_at: str       # ✓ ISO 8601 string if needed
    metadata: dict        # ✓ Plain dict
```

---

## 6. Loaders Return Strings (Not Objects)

### Decision
Loaders return **plain text strings**, not document objects.

### Rationale
- **Chunkers don't care where text came from** — Same algorithm works on `.txt`, `.pdf`, `.md`
- **Separation of concerns** — Loading is orthogonal to chunking
- **Simple contracts** — `load(path: str) -> str` is trivial to understand
- **Composable** — Can chain loaders and preprocessors: `load() → preprocess() → chunk()`

### Future Enhancement?
If needed, loaders could return metadata alongside text:
```python
class LoadResult(NamedTuple):
    text: str
    metadata: dict  # {"source": "file.pdf", "page": 1, ...}
```

But for now: keep it simple.

---

## 7. Metadata as Open Dict (Not Structured)

### Decision
Chunk `metadata` is a **free-form `dict`**, not a structured dataclass.

### Rationale
- **Flexible** — Loaders, chunkers, and consumers can attach any context
- **Extensible** — New use cases don't require schema changes
- **Loosely coupled** — Metadata doesn't constrain chunk design
- **Real-world documents vary** — PDF pages, HTML footnotes, markdown headings—structure differs widely

### Examples
```python
chunk.metadata = {
    "source": "document.pdf",
    "page": 5,
    "heading": "Introduction",
    "language": "en"
}
```

### Tradeoff
- No schema validation (but can add in Phase 2 if needed)
- Consumers must handle missing keys
- **But:** Flexibility is worth it for early phases

---

## 8. Configuration via Constructor (Not Config Files)

### Decision
Chunkers and loaders accept **configuration parameters in `__init__`**, not external config files.

### Rationale
- **Pythonic** — Follows standard library conventions
- **Testable** — Easy to create different configs for different tests
- **Composable** — Can create multiple instances with different settings
- **Explicit** — No hidden configuration state

### Example
```python
# Good: configuration at instantiation
chunker = HierarchicalChunker(
    max_chunk_size=1000,
    overlap=100
)

# Bad: hidden config file
# chunker = HierarchicalChunker()  # Reads from config.yaml?
```

### Future Enhancement?
Can add optional YAML/JSON config file loading:
```python
config = load_config("chunker_config.yaml")
chunker = HierarchicalChunker(**config)
```

But the core design keeps constructor-based config as primary.

---

## 9. Phases Are Sequential (Not Parallel)

### Decision
Each phase builds on the last; **no parallel work across phases** before prior phases complete.

### Rationale
- **Clear dependencies** — Phase 2 analysis needs Phase 1 chunker output
- **Design certainty** — Later phases inform earlier decisions (e.g., what metrics to compute)
- **Resource focus** — Full team attention on one phase prevents thrashing
- **Clear milestones** — Each phase completion is a checkpoint

### Phase Dependencies
```
Phase 1: Hierarchical Chunking
    ↓ (Phase 1 complete)
Phase 2: Analysis & Histograms
    ↓ (Phase 2 complete)
Phase 3: Recommendation Engine
```

### Exception
Bug fixes and documentation updates in earlier phases are welcome during later phases.

---

## 10. Python 3.11+ Only

### Decision
Support **Python 3.11+** only, not older versions.

### Rationale
- **Type hints leverage** — Better syntax (PEP 604: `str | None`, PEP 589: `TypedDict`)
- **Modern stdlib** — `zoneinfo`, `tomllib`, improved `asyncio`
- **Lower maintenance burden** — Fewer `if sys.version_info` checks
- **Clear cutoff** — Easier to explain than "3.8, 3.9, 3.10, 3.11+"
- **Timeline** — 3.11 was released Oct 2022; reasonable baseline in 2024+

### Consequence
We can use:
- `str | None` instead of `Optional[str]`
- `list[str]` instead of `List[str]`
- No `from __future__ import annotations` needed (though we use it for clarity)

---

## Open Questions (To Resolve)

These are decision points that remain open for Phase 2+:

1. **Token counting?** Should `Chunk` store `token_count` alongside `char_count`?
   - Depends on LLM integration needs
   - Decision point: Phase 2 analysis review

2. **Validation strictness?** Move to `pydantic` when validation requirements emerge?
   - Decision point: Phase 2 initial design

3. **Async loaders?** Support async document loading (e.g., from APIs)?
   - Decision point: Phase 2 loader expansion

4. **Config files?** Add YAML/JSON config file support?
   - Decision point: Phase 2 or 3 (depends on deployment needs)

5. **Database storage?** Add ORM support (SQLAlchemy) for chunk persistence?
   - Decision point: Phase 3 (if recommender needs versioning)

---

## Questions or Disagreement?

If you disagree with any design choice:

1. **Understand the rationale** — Read this document first
2. **Open an issue** — Propose your alternative with reasoning
3. **Discuss before coding** — Get feedback from team before implementing
4. **Respect current decisions** — Honor existing patterns in Phase 1; propose changes for future phases

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full contribution process.
