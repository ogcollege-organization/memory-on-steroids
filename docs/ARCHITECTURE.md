# Software Architecture

## 1. Purpose

This document describes the software architecture of Memory on Steroids and the responsibilities of its major modules.

It is intended for contributors who need to understand where functionality belongs before changing or extending the codebase.

The package is a framework-agnostic memory-management library inspired by CoALA. It is not a complete agent framework.

## 2. Architectural goals

The architecture aims to:

- Keep memory concepts explicit and typed.
- Separate storage, retrieval, lifecycle, and adaptive learning responsibilities.
- Allow applications to provide alternative memory-storage implementations.
- Avoid mandatory dependencies on an LLM provider or agent framework.
- Keep the public API understandable and testable.
- Allow individual subsystems to evolve without coupling the whole package to one implementation.

## 3. High-level component view

```text
Application / Agent
        |
        v
Memory on Steroids
        |
        +--------------------+
        |                    |
        v                    v
     Models               Config
        |
        +--------------------+
        |          |         |
        v          v         v
     Storage   Retrieval  Adaptive
                  |          |
                  v          v
               Lifecycle  Adaptive State
```

This is a conceptual module view. The exact runtime call sequence depends on how an application composes the components.

## 4. Package areas

The current project documentation describes the following package areas:

```text
src/memory_on_steroids/
├── models/
├── types/
├── storage/
├── retrieval/
├── lifecycle/
├── adaptive/
│   └── state/
└── config.py
```

### 4.1 `models/`

Defines structured data objects used by the library, including memory, query, and adaptive-learning models.

Contributors should keep models focused on representing data and its invariants. Avoid putting storage-specific or provider-specific behaviour into general-purpose models unless there is a clear architectural reason.

### 4.2 `types/`

Contains shared enumerations and type definitions, including memory categories, decay strategies, and feedback-source types.

Use existing shared types rather than introducing duplicate string conventions across modules.

### 4.3 `storage/`

Defines the memory storage abstraction and storage implementations.

The released package includes an `InMemoryStore`. The storage abstraction is intended to allow alternative backends to be implemented without changing higher-level memory-management code.

A custom backend must satisfy the actual `MemoryStore` interface in the source tree. Consult that interface before implementing a backend; do not infer method signatures from this document.

### 4.4 `retrieval/`

Contains retrieval orchestration and ranking-related functionality.

The documented architecture includes a `RetrievalEngine`, rank-fusion functionality, and a `MemoryRanker` abstraction.

Retrieval changes should preserve a clear separation between:

- Candidate selection.
- Ranking signals.
- Rank fusion.
- Lifecycle-related scoring.
- Result limits and filtering.

Do not assume that semantic similarity search is built into every storage backend. The current in-memory implementation and any future vector or hybrid backend may have different retrieval capabilities.

### 4.5 `lifecycle/`

Contains lifecycle-related scoring and decay strategies.

The released documentation identifies exponential and hybrid decay strategies.

Lifecycle code should not silently impose the same policy on all memory types. Changes to retention or decay semantics should be explicit, configurable, and covered by tests.

### 4.6 `adaptive/`

Contains adaptive-learning components, including the adaptive learner, feature extraction, strategy abstractions, and learning coordinator.

The documented learner uses online logistic regression to learn memory-priority patterns from feedback and includes cold-start handling.

Keep the responsibilities distinct:

- Feature extraction prepares model inputs.
- The learner updates the adaptive model.
- The coordinator orchestrates learning and state handling.
- The state backend persists and restores adaptive state.

Consult the current source and tests for exact method contracts.

### 4.7 `adaptive/state/`

Contains adaptive-state persistence implementations. The released package documentation identifies in-memory, JSON, and SQLite state backends.

These backends persist adaptive model state. They do not automatically make records in `InMemoryStore` persistent.

## 5. Data and state boundaries

The following concepts must remain distinct:

| Concept | Meaning |
|---|---|
| Memory record | Information stored by the memory subsystem |
| Memory store | Backend responsible for memory-record operations |
| Retrieval result | Memory selected or ranked for a query |
| Lifecycle score | A score or signal associated with lifecycle policy |
| Adaptive model | Learned parameters or state used by adaptive learning |
| Adaptive state store | Backend used to persist adaptive model state |

Do not describe adaptive-state persistence as persistent memory-record storage.

## 6. Storage and framework independence

Applications may integrate the library with an agent framework or LLM provider, but those integrations should remain optional.

A storage backend should be introduced behind the storage abstraction. Avoid leaking database-specific query objects, connection types, or vendor-specific behaviour into the public models unless the abstraction explicitly requires it.

When proposing a new backend, document:

- How it implements the storage contract.
- Whether it is synchronous or asynchronous.
- How it handles identifiers and updates.
- How it handles metadata and filtering.
- Whether it provides persistence across restarts.
- Any additional dependencies.
- Its limitations and consistency behaviour.

## 7. Testing expectations

Changes should include tests at the appropriate level.

- **Model tests:** Validate data construction and model behaviour.
- **Storage tests:** Validate CRUD and query semantics.
- **Retrieval tests:** Validate filtering, ranking, and result ordering.
- **Lifecycle tests:** Validate scoring and boundary conditions.
- **Adaptive tests:** Validate feature extraction, updates, cold-start behaviour, and state restoration.
- **Integration tests:** Validate interactions between modules.

Prefer deterministic tests. Avoid tests that depend on network services or external model providers unless they are explicitly marked as integration tests and can be run separately.

## 8. Compatibility

Memory on Steroids is published as a Python package. Public API changes can affect downstream users.

Before changing a public class, function, enum, constructor, or method:

1. Search for its use across the package and tests.
2. Identify whether it is part of the documented public API.
3. Consider backward compatibility.
4. Add or update tests.
5. Update documentation and examples.
6. Explain breaking changes in the release notes.

Do not rename or remove public interfaces as part of an unrelated refactor.

## 9. Source of truth

This document describes architectural responsibilities, not every implementation detail.

For exact signatures, defaults, validation rules, and behaviour, the source code and tests are authoritative. If this document conflicts with the implementation, raise the discrepancy rather than silently assuming either is correct.
