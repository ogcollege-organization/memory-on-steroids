# Design Decisions

## 1. Purpose

This document records the architectural principles that should guide changes to Memory on Steroids.

It is intended to reduce accidental inconsistency as more contributors work on the project.

These decisions describe the current project direction. A contributor proposing a change to one of them should explain the motivation, alternatives, trade-offs, migration impact, and tests.

## 2. Framework independence

**Decision:** The core library should not require a particular LLM provider, vector database, or agent framework.

**Rationale:** Memory management should be reusable across different agent architectures.

**Implication:** Integrations should be optional and should not introduce mandatory dependencies into the core package without a strong justification.

## 3. Distinct memory categories

**Decision:** Preserve the distinction between working, episodic, semantic, and procedural memory.

**Rationale:** These categories have different purposes and lifecycle characteristics.

**Implication:** Features that affect classification, retrieval, or retention must consider memory type explicitly.

## 4. Pluggable storage

**Decision:** Keep memory storage behind the `MemoryStore` abstraction.

**Rationale:** Applications should be able to provide alternative backends without rewriting retrieval and lifecycle components.

**Implication:** Backend-specific behaviour should remain behind the storage boundary. New implementations must satisfy the actual interface and its tested semantics.

## 5. Separate memory-record and adaptive-state persistence

**Decision:** Treat memory-record storage and adaptive-model-state storage as separate responsibilities.

**Rationale:** They represent different data and have different lifecycle and consistency requirements.

**Implication:** Do not describe JSON or SQLite adaptive-state persistence as persistent storage for `InMemoryStore` records.

## 6. No universal time-based decay

**Decision:** Do not assume that every memory should lose priority merely because time has passed.

**Rationale:** Age is not the same as irrelevance, invalidity, or low utility.

**Implication:**

- Working memory may be task-scoped.
- Episodic retrieval may consider recency alongside importance and context.
- Semantic knowledge should remain stable unless evidence warrants an update.
- Validated procedural knowledge should remain reusable unless execution evidence or environmental changes justify revision.

This is a design principle for lifecycle development. It must not be described as a fully implemented category-aware policy unless the implementation supports it.

## 7. Stable knowledge must still be updateable

**Decision:** Stable-by-default does not mean immutable.

**Rationale:** Semantic facts can become outdated and procedures can become incompatible with changed environments.

**Implication:** Prefer evidence-based correction, supersession, and versioning over unconditional retention or unconditional deletion.

## 8. Consolidation should be evidence-driven

**Decision:** Do not automatically promote every repeated episode into semantic knowledge or procedural memory.

**Rationale:** Repetition does not necessarily establish causality, correctness, or general applicability.

**Implication:** Consolidation should consider evidence, context, counterexamples, confidence, and provenance.

## 9. Preserve provenance where possible

**Decision:** Derived knowledge should retain links to source experiences when supported by the data model.

**Rationale:** Provenance enables auditing, correction, and dependency-aware unlearning.

**Implication:** New consolidation designs should explain how source references are represented and maintained.

## 10. Adaptive changes must be measurable

**Decision:** Do not treat a model-generated claim of improvement as proof of improvement.

**Rationale:** Adaptive systems can reinforce noise or regress without external evaluation.

**Implication:** Changes to ranking or learning should include tests and, where appropriate, measurable benchmarks.

## 11. Public API stability

**Decision:** Treat documented public interfaces as compatibility-sensitive.

**Rationale:** Downstream users install the package from PyPI and may depend on its API.

**Implication:** Breaking changes require explicit discussion, documentation, and appropriate release/versioning decisions.

## 12. Document implementation status accurately

**Decision:** Clearly distinguish implemented features from proposed architecture and research directions.

**Rationale:** Contributors and users need to know what the current release actually supports.

**Implication:** Roadmap items must not be presented as working functionality. Source code and tests remain authoritative for exact implementation behaviour.
