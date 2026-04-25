# Contributing to Chunking Intelligence Library

Thank you for your interest in contributing! This guide explains how to work on the project, submit changes, and maintain code quality.

## Getting Started

1. **Fork and clone** the repository
2. **Install for development:**
   ```bash
   pip install -e ".[dev]"
   ```
3. **Create a feature branch** (see Branch Naming below)
4. **Make your changes** (see Code Standards in CLAUDE.md)
5. **Test and lint** (see Testing & Linting below)
6. **Submit a pull request** (see PR Workflow below)

## Branch Naming

Use descriptive names with prefixes:

- `feature/` — New functionality (`feature/pdf-loader`, `feature/recommendation-engine`)
- `fix/` — Bug fixes (`fix/chunk-id-uniqueness`, `fix/memory-leak`)
- `docs/` — Documentation (`docs/expand-readme`, `docs/add-api-reference`)
- `refactor/` — Code restructuring (`refactor/loader-base-class`)
- `test/` — Test additions (`test/hierarchical-edge-cases`)

**Example:** `feature/add-html-loader`, `fix/char-count-regression`

## Code Standards

See [CLAUDE.md](CLAUDE.md) for detailed coding standards including:
- Type hints requirements
- Docstring format
- Error handling patterns
- Import organization
- Abstract method implementation

**Quick checklist:**
- ✅ Module docstring on every file (one-liner + explanation)
- ✅ Full type hints on all functions and methods
- ✅ Docstring on every function, method, and class
- ✅ Module-level and class-level docstrings (Google-style)
- ✅ No bare `except:` — always specify exception types
- ✅ All loaders/chunkers extend base classes
- ✅ Line length ≤ 88 characters (ruff enforces)

## Testing

**Add tests for all new code:**

```bash
# Run all tests
pytest

# Run tests in a directory
pytest tests/chunkers/

# Run a specific test
pytest tests/chunkers/test_hierarchical.py::test_name

# Run with verbose output
pytest -v

# Run with coverage (install pytest-cov first)
pytest --cov=chunking_lib
```

**Test structure mirrors source:**
```
source: chunking_lib/chunkers/hierarchical.py
tests:  tests/chunkers/test_hierarchical.py

source: chunking_lib/models/chunk.py
tests:  tests/models/test_chunk.py
```

**Minimum coverage expectations:**
- New features: ≥ 80% code coverage
- Bug fixes: tests that reproduce the bug, then verify the fix
- Refactoring: ≥ 90% to maintain existing behavior

## Linting & Formatting

**Before committing, run:**

```bash
# Check for style issues
ruff check chunking_lib/

# Auto-fix issues
ruff check --fix chunking_lib/

# Format code
ruff format chunking_lib/
```

**CI enforces:**
- `ruff check` — No style violations (E, F, I rules)
- `pytest` — All tests pass
- Python 3.11+ compatibility

**Commit-time hook** (optional):
```bash
# Add pre-commit hook to auto-lint
echo '#!/bin/bash\nruff check --fix chunking_lib/' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Commit Messages

Use clear, descriptive commit messages:

```
Short summary (50 chars or less)

Optional longer explanation (wrap at 72 chars).
Explain WHAT changed and WHY, not HOW.

Examples:

  ✓ Add hierarchical chunking algorithm
  ✓ Fix UUID uniqueness bug in Chunk model
  ✓ Refactor BaseLoader to reduce duplication
  ✗ Fix stuff
  ✗ Update code
```

**Atomic commits:** Each commit should be a complete, testable unit. Avoid bundling unrelated changes.

## Pull Request Workflow

### Before opening a PR:

1. **Sync with main:** `git pull origin main`
2. **Test locally:**
   ```bash
   pytest
   ruff check --fix chunking_lib/
   ```
3. **Verify your changes** against the phase goals in SPEC.md

### Opening a PR:

Use this template in your PR description:

```markdown
## What
Brief description of changes

## Why
Motivation and context (link to issue if applicable)

## How
Technical approach and key decisions

## Testing
How to verify the changes work

## Checklist
- [ ] Tests pass (`pytest`)
- [ ] Linting passes (`ruff check`)
- [ ] Type hints complete
- [ ] Docstrings added
- [ ] No new warnings or errors
```

### PR Review Process:

- At least one approval required before merge
- CI must pass (linting + tests)
- All comments must be addressed
- Squash commits on merge (keep history clean)

## Issues & Bug Reports

**Before opening an issue:**
- Search existing issues to avoid duplicates
- Check the SPEC.md for expected behavior
- Test against the latest `main` branch

**When reporting a bug:**
1. Minimal reproducible example (code snippet)
2. Expected vs actual behavior
3. Environment (OS, Python version, package versions)
4. Error traceback (if applicable)

**Example:**
```markdown
### Bug: UUID not unique in Chunk instantiation

When creating multiple Chunk instances rapidly, IDs are sometimes duplicated.

**Code:**
```python
chunks = [Chunk(text=f"chunk{i}", level=0) for i in range(100)]
ids = [c.id for c in chunks]
print(len(set(ids)))  # Expected: 100, Got: 87
```

**Environment:**
- OS: macOS 14.3
- Python: 3.11.4
- chunking-lib: 0.1.0
```

## Design & Architecture Questions

For significant changes (new loaders, chunking strategies, analysis modules):

1. Open a discussion issue first
2. Reference [DESIGN.md](DESIGN.md) and [SPEC.md](SPEC.md)
3. Propose your approach
4. Get feedback before implementing

This prevents wasted effort on approaches that conflict with the project's direction.

## Documentation

**Update documentation when:**
- Adding a new public API
- Changing behavior of existing functions
- Adding a new loader or chunker
- Fixing a bug that reveals documentation gaps

**Files to update:**
- [README.md](README.md) — Usage examples, features, installation
- [CLAUDE.md](CLAUDE.md) — Developer conventions and standards
- [SPEC.md](SPEC.md) — Architecture and phase requirements
- [DESIGN.md](DESIGN.md) — Design decisions and rationale
- Docstrings — In the code itself

## Questions?

- Check [CLAUDE.md](CLAUDE.md) for developer guidance
- See [SPEC.md](SPEC.md) for project roadmap
- Review [DESIGN.md](DESIGN.md) for architectural decisions
- Open a discussion issue for clarification

## Licensing

By contributing, you agree that your changes are licensed under the same license as the project (MIT).

---

Thank you for contributing! 🎉
