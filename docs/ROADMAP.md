# Roadmap

## Project direction

Memory on Steroids is a modular, framework-agnostic memory-management library for AI agents, inspired by CoALA.

The long-term direction is to provide stronger foundations for structured memory, lifecycle-aware retrieval, and feedback-driven adaptation.

This roadmap is a planning document. Items marked as planned or under exploration are not necessarily available in the current release.

## Current release: 0.1.0

The published package documents the following capabilities:

- Four memory categories: working, episodic, semantic, and procedural.
- Memory models and structured queries.
- `MemoryStore` abstraction and `InMemoryStore`.
- CRUD operations and filtered search.
- Retrieval engine and rank fusion.
- Exponential and hybrid lifecycle decay strategies.
- Feedback-driven adaptive learning using online logistic regression.
- Cold-start handling.
- Adaptive-state persistence using in-memory, JSON, and SQLite backends.

See the [PyPI project page](https://pypi.org/project/memory-on-steroids/) and the repository README for installation and usage.

## Development areas

### 1. Storage and infrastructure

- [ ] Additional persistent memory-record backends.
- [ ] Storage conformance tests.
- [ ] Clear persistence and consistency guarantees.
- [ ] Improved metadata and query handling.
- [ ] Migration and compatibility guidance for persistent backends.

### 2. Retrieval and ranking

- [ ] More configurable ranking composition.
- [ ] Better evaluation of rank-fusion behaviour.
- [ ] Context-aware retrieval.
- [ ] Decision-aware retrieval research.
- [ ] Retrieval benchmarks and reproducible evaluation datasets.

### 3. Lifecycle management

- [ ] Category-aware lifecycle policies.
- [ ] Explicit distinction between decay, expiration, archival, invalidation, and deletion.
- [ ] More flexible retention configuration.
- [ ] Lifecycle boundary and regression tests.

### 4. Knowledge management

- [ ] Episodic-to-semantic consolidation.
- [ ] Provenance for derived memories.
- [ ] Contradiction detection and resolution.
- [ ] Temporal validity and supersession.
- [ ] Controlled forgetting and unlearning.

### 5. Adaptive learning

- [ ] Expanded feedback models.
- [ ] Better evaluation of cold-start behaviour.
- [ ] Robustness to noisy and contradictory feedback.
- [ ] Adaptive retrieval experiments.
- [ ] Versioning and compatibility for persisted adaptive state.

### 6. Ecosystem

- [ ] Agent framework integration examples.
- [ ] Practical end-to-end examples.
- [ ] Benchmark suite.
- [ ] Contributor documentation.
- [ ] More comprehensive API documentation.

## How to contribute to the roadmap

Before implementing a substantial roadmap item:

1. Search existing issues and pull requests.
2. Open an issue describing the problem and proposed approach.
3. Identify affected modules and public interfaces.
4. Discuss lifecycle, compatibility, and testing implications.
5. Submit a focused implementation with tests and documentation.

A roadmap checkbox should only be marked complete after the functionality exists, is tested, and is documented accurately.
