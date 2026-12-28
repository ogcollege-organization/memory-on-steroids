# Contributing to Memory on Steroids

Thank you for your interest in contributing to Memory on Steroids.

This project is an open-source, framework-agnostic Python library for memory management in AI agents. Contributions to code, tests, documentation, examples, and research-informed design are welcome.

Before contributing, please read this guide and the relevant documents in [`docs/`](docs/).

## 1. Understand the project

Memory on Steroids is inspired by [CoALA: Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427).

Start with:

1. [`docs/COGNITIVE_ARCHITECTURE.md`](docs/COGNITIVE_ARCHITECTURE.md) — concepts and memory categories.
2. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — package responsibilities and module boundaries.
3. [`docs/MEMORY_LIFECYCLE.md`](docs/MEMORY_LIFECYCLE.md) — lifecycle and retention principles.
4. [`docs/ADAPTIVE_LEARNING.md`](docs/ADAPTIVE_LEARNING.md) — feedback-driven learning.
5. [`docs/DESIGN_DECISIONS.md`](docs/DESIGN_DECISIONS.md) — architectural constraints.
6. [`docs/ROADMAP.md`](docs/ROADMAP.md) — development directions.

The README contains installation and usage examples.

## 2. Set up your development environment

The package requires Python 3.12 or later.

Clone the repository:

```bash
git clone https://github.com/rahul-1729/memory-on-steroids.git
cd memory-on-steroids
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the project in editable mode using the development workflow supported by the repository's `pyproject.toml`.

For example, if the project uses `uv`:

```bash
uv sync --dev
```

If the development dependency group or command differs in the current `pyproject.toml`, follow the repository configuration rather than adding dependencies manually.

Run the existing test suite:

```bash
pytest
```

## 3. Find an issue

Before starting work:

1. Check open issues and existing pull requests.
2. Look for an issue labelled for contributors or documentation.
3. Comment on the issue if you intend to work on it.
4. For a substantial change, discuss the design before implementation.

If no issue exists, open one describing the problem, expected behaviour, and proposed approach.

Avoid starting duplicate work without checking with maintainers.

## 4. Contribution areas

Contributions are welcome in the following areas:

- Memory models and storage.
- Retrieval and ranking.
- Lifecycle management.
- Adaptive learning.
- Testing and benchmarks.
- Documentation and examples.
- Optional integrations.

See [`docs/ROADMAP.md`](docs/ROADMAP.md) for potential development areas.

## 5. Engineering principles

Please follow these project principles:

- Keep the core library framework-agnostic.
- Preserve the distinction between working, episodic, semantic, and procedural memory.
- Keep storage, retrieval, lifecycle, and adaptive-learning responsibilities separate.
- Do not introduce universal decay assumptions for all memory categories.
- Distinguish memory-record persistence from adaptive-state persistence.
- Preserve provenance when implementing derived knowledge, where supported.
- Avoid adding mandatory dependencies without discussion.
- Prefer focused, testable changes.
- Do not claim planned capabilities are already implemented.

## 6. Tests

Every behaviour change should include appropriate tests.

Depending on the change, test:

- Normal operation.
- Invalid inputs.
- Boundary conditions.
- Empty results.
- Update and deletion behaviour.
- Ordering and filtering.
- Persistence and restoration.
- Backward compatibility.

Run the relevant tests during development and the full test suite before submitting a pull request:

```bash
pytest
```

Do not remove or weaken existing tests simply to make a change pass.

## 7. Code and documentation changes

Keep pull requests focused. Avoid combining unrelated refactors, feature additions, and formatting changes.

Update documentation whenever a change affects:

- Public API behaviour.
- Configuration.
- Installation.
- Examples.
- Persistence guarantees.
- Lifecycle semantics.
- Compatibility.
- Project status.

Examples in documentation should be checked against the actual package API.

## 8. Pull request process

A good pull request should include:

- A clear title.
- The problem being solved.
- A concise explanation of the implementation.
- Tests added or updated.
- Test results.
- Documentation updates.
- Any compatibility or migration considerations.

Suggested pull request structure:

```markdown
## Summary
What does this PR change?

## Motivation
Why is the change needed?

## Implementation
How was the change implemented?

## Testing
Which tests were added or executed?

## Compatibility
Does this affect public APIs or persisted state?

## Documentation
Which documentation was updated?
```

## 9. Architectural changes

Changes to public APIs, memory semantics, lifecycle policies, adaptive-state formats, or module boundaries should be discussed before implementation.

For significant proposals, explain:

1. The problem.
2. The proposed design.
3. Alternatives considered.
4. Trade-offs.
5. Affected modules.
6. Compatibility implications.
7. Testing strategy.

A design discussion is especially important when a change affects the meaning or lifecycle of existing memory records.

## 10. Reporting bugs

When opening a bug report, include:

- Python version.
- Package version or commit.
- Operating system, where relevant.
- Minimal reproducible example.
- Expected behaviour.
- Actual behaviour.
- Relevant traceback or test output.

Do not include API keys, credentials, private user data, or other secrets in issue reports.

## 11. Communication

Be respectful and constructive in issues, reviews, and discussions.

Technical disagreements should focus on evidence, trade-offs, maintainability, and the project's documented design principles.

Thank you for helping improve Memory on Steroids.
