# Adaptive Learning

## 1. Purpose

This document explains the adaptive-learning concepts and module boundaries in Memory on Steroids.

The released package includes a feedback-driven adaptive learning component using online logistic regression, feature extraction, cold-start handling, and adaptive-state persistence.

This document distinguishes those released capabilities from broader research directions such as automatic knowledge consolidation and self-modifying procedures.

## 2. What adaptive learning means in this project

Adaptive learning uses feedback to update a model that helps prioritize memories.

It does not mean that the package retrains the underlying LLM.

Potential agent-level adaptation can happen through changes to external memory models, retrieval policies, or validated procedures. The current adaptive learner should be described according to its implemented responsibility: learning memory-priority patterns from feedback.

## 3. Conceptual feedback loop

```text
Agent retrieves a memory
          |
          v
Application uses the memory
          |
          v
Feedback becomes available
          |
          v
AdaptiveFeedback is created
          |
          v
Feature extraction
          |
          v
Adaptive learner update
          |
          v
Adaptive model state
          |
          v
Future memory prioritization
```

The agent application is responsible for deciding when and how feedback is generated. The library provides components for processing feedback and updating adaptive state.

## 4. Released components

The documented adaptive module includes:

| Component | Responsibility |
|---|---|
| `AdaptiveFeatureExtractor` | Extracts features used by the adaptive learner. |
| `AdaptiveLearner` | Updates the adaptive model using feedback. |
| `AdaptiveLearningCoordinator` | Coordinates feature extraction, learning, and state handling. |
| `AdaptiveStrategy` | Defines an adaptive strategy abstraction. |
| Adaptive state backends | Save and restore adaptive model state. |

Consult the source code for exact signatures, defaults, and validation rules.

## 5. Feedback

Feedback is represented using `AdaptiveFeedback`.

The README example demonstrates fields including:

- `memory_id`
- `relevance_score`
- `source`

Feedback sources are represented using `FeedbackSource`.

Feedback quality matters. A model trained on noisy, inconsistent, or incorrectly attributed feedback can learn poor priorities.

Applications should distinguish explicit user feedback from inferred or automatically generated signals. They should not treat every retrieval or every successful task as proof that a memory was relevant.

## 6. Online logistic regression

The released adaptive learner uses online logistic regression to learn memory-priority patterns from feedback.

Online learning updates model state as feedback arrives, rather than requiring a complete offline training run for every update.

Contributors working on this component should pay attention to:

- Feature consistency.
- Input validation.
- Numerical stability.
- Cold-start behaviour.
- Reproducibility.
- State serialization and restoration.
- Tests for positive, negative, and boundary feedback.

Do not change feature meanings or model-state formats casually. Such changes can affect previously persisted adaptive state.

## 7. Cold-start handling

A new agent or memory may have little or no feedback history.

Cold-start behaviour should be explicit and predictable. The learner should not assume that a lack of feedback means a memory is irrelevant.

When modifying cold-start handling, document:

- What happens before sufficient feedback exists.
- Which baseline or fallback is used.
- When learned predictions begin to influence priority.
- How the transition is tested.

Use the implementation and tests as the authority for the current behaviour.

## 8. Adaptive-state persistence

The released package documentation identifies in-memory, JSON, and SQLite adaptive-state backends.

Adaptive-state persistence stores the learned model state so it can be restored later.

It is separate from memory-record persistence:

- `InMemoryStore` holds memory records in memory.
- Adaptive-state backends persist adaptive model state.
- Persisting the adaptive model does not automatically persist the memory records referenced by it.

Contributors should preserve this boundary unless a separately designed feature intentionally changes it.

## 9. Evaluation

A change to adaptive learning should be evaluated against measurable behaviour.

Potential evaluation dimensions include:

- Prediction or ranking quality.
- Performance with limited feedback.
- Stability across sequential updates.
- Sensitivity to noisy feedback.
- State save-and-restore consistency.
- Regression against existing behaviour.

Use deterministic unit tests for mathematical and state behaviour. Where benchmarks are introduced, document the dataset, baseline, metrics, and limitations.

## 10. Future research directions

The following are research or development directions, not claims about current package functionality:

- More expressive feedback signals.
- Category-aware adaptive policies.
- Context-aware memory prioritization.
- Better handling of contradictory feedback.
- Evaluation of long-term adaptation.
- Linking validated experiences to procedural improvements.
- Safe, auditable updates to agent workflows.

## 11. Contributor checklist

Before submitting an adaptive-learning change, verify:

- [ ] The purpose of the change is clearly stated.
- [ ] Feature semantics are documented.
- [ ] Cold-start behaviour is considered.
- [ ] Invalid and boundary inputs are tested.
- [ ] Persistence compatibility is considered.
- [ ] Existing tests pass.
- [ ] Documentation reflects actual behaviour.
- [ ] No claim of LLM-weight training or autonomous self-improvement is made unless implemented.
