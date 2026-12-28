# Memory Lifecycle

## 1. Purpose

This document describes the lifecycle concepts that guide memory management in Memory on Steroids.

It establishes shared terminology for contributors working on extraction, classification, storage, retrieval, updating, consolidation, decay, archival, and forgetting.

The lifecycle described here is a project-level conceptual model. It is not a claim that every stage is implemented in the current release.

## 2. Lifecycle overview

```text
Information or experience
          |
          v
      Extraction
          |
          v
     Classification
          |
          v
        Storage
          |
          v
       Retrieval
          |
          v
        Updating
          |
          v
     Consolidation
          |
          v
  Archival / Forgetting
```

These stages are not necessarily a one-way pipeline. A memory can be retrieved and updated repeatedly, and consolidation may use multiple existing records.

## 3. Extraction

Extraction identifies information that may be useful beyond the immediate model response or task.

Potential sources include:

- User interactions.
- Task outcomes.
- Tool observations.
- Explicit feedback.
- External information verified by the application.

Not every statement should become a memory. Extraction should consider usefulness, reliability, relevance, sensitivity, and the application's retention requirements.

Do not store private or sensitive information merely because it appears in a conversation. Applications remain responsible for appropriate consent, data minimization, and deletion handling.

## 4. Classification

Classify information according to its role:

| Question | Likely category |
|---|---|
| Is this needed for the active task? | Working |
| Does this describe a particular event? | Episodic |
| Does this express generalized knowledge? | Semantic |
| Does this describe how to perform a task? | Procedural |

Classification should be based on meaning and intended use, not keywords alone.

A deployment failure is episodic. A generalized lesson derived from verified deployment experiences may be semantic. A reusable deployment checklist may be procedural.

## 5. Storage

Storage concerns the representation and persistence of memory records.

The released package includes an in-memory memory store and a storage abstraction. The in-memory backend is useful for development and testing but does not persist records across process restarts.

Adaptive-state persistence is a separate facility. JSON or SQLite adaptive-state storage does not automatically persist memory records held by the in-memory store.

A persistent memory-record backend should be designed against the actual `MemoryStore` interface.

## 6. Retrieval

Retrieval selects memories that may help with a current task or decision.

Useful signals can include:

- Query relevance.
- Memory type.
- Source.
- Metadata.
- Time constraints.
- Importance.
- Lifecycle-related scores.
- Feedback-derived priority.

No single signal should be assumed to be sufficient in every application.

A semantically similar memory may be outdated, contextually inappropriate, or less useful than a more specific experience.

Retrieval should respect explicit query filters and should not silently return memories from incompatible categories.

## 7. Lifecycle scoring and decay

The released package documents exponential and hybrid decay strategies.

Decay is a lifecycle or prioritization mechanism. It should not be confused with deleting a record, invalidating knowledge, or archiving a record.

### 7.1 Project position on universal decay

**Memory on Steroids does not adopt universal time-based decay as a design principle.**

The passage of time alone does not establish that information is less valid or useful.

| Memory type | Default design consideration |
|---|---|
| Working | Task completion or state replacement may justify cleanup. |
| Episodic | Recency may influence retrieval, alongside importance and context. |
| Semantic | Do not reduce priority solely because time has passed. |
| Procedural | Do not reduce priority solely because time has passed. |

This is a design position for category-aware lifecycle development. It should not be misrepresented as a claim that the current release automatically applies these category-specific policies.

### 7.2 Different lifecycle operations

Keep these concepts separate:

- **Expiration:** A record is no longer retained after a defined condition or time.
- **Decay:** A score or priority changes according to a policy.
- **Archival:** A record is moved out of an active set while remaining available for historical use.
- **Invalidation:** A record is marked as no longer valid for current use.
- **Supersession:** A newer or corrected record replaces the current claim while the historical record may remain.
- **Deletion:** A record is removed according to application or user requirements.
- **Unlearning:** Incorrect information or its influence is deliberately corrected or removed.

A change to one operation must not be described as implementing all the others.

## 8. Updating and contradiction handling

New information can confirm, extend, correct, or contradict an existing memory.

Before updating a memory, an implementation may need to consider:

- Source reliability.
- Observation time.
- Explicit corrections.
- Context and scope.
- Whether the information is temporary or durable.
- Whether the new information supersedes the old information.

Do not overwrite a historical record merely because a newer statement exists. Preserve history when it is useful and permitted, while making current validity explicit.

## 9. Consolidation

Consolidation derives more general information from one or more experiences.

Example:

```text
Episodic experience A:
Deployment failed because a required environment variable was missing.

Episodic experience B:
Deployment failed because a secret was not configured.

Episodic experience C:
Deployment failed because configuration was incomplete.
                  |
                  v
       Pattern identification
                  |
                  v
        Evidence evaluation
                  |
                  v
        Generalized knowledge
```

A possible semantic result is:

"Validate required environment variables and secrets before deployment."

Consolidation should not be automatic promotion based solely on repetition. It should consider whether the experiences are genuinely related, whether there are counterexamples, and whether the generalization is supported.

### 9.1 Provenance

Where consolidation creates derived knowledge, preserve references to its source experiences when supported by the data model.

Provenance helps with:

- Auditing the origin of a claim.
- Reviewing incorrect generalizations.
- Updating derived knowledge.
- Explaining why a memory exists.
- Tracing dependencies during unlearning.

Do not claim that provenance-aware consolidation is implemented unless the relevant code and tests exist.

## 10. Forgetting and unlearning

A memory system needs ways to handle information that should no longer influence an agent.

Examples include:

- Incorrect facts.
- Obsolete procedures.
- Redundant records.
- Information that a user has asked to delete.
- Derived knowledge based on a disproven assumption.

When removing a source memory, consider whether derived semantic or procedural memories depend on it. Deleting one record may not remove its influence if that information was copied or consolidated elsewhere.

Deletion requirements must also respect the application's privacy and data-retention obligations.

## 11. Contributor guidance

Any lifecycle change should specify:

1. Which memory types it affects.
2. Whether it changes score, validity, retention, or deletion.
3. What triggers the operation.
4. Whether the operation is reversible.
5. How provenance is handled.
6. How conflicts are resolved.
7. How behaviour is tested.
8. Whether it changes public API behaviour.

Prefer explicit policies and deterministic tests over hidden lifecycle behaviour.
