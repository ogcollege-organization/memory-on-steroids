# Cognitive Architecture

## 1. Purpose

This document explains the cognitive concepts that inform Memory on Steroids and the terminology contributors should use when designing memory-related functionality.

Memory on Steroids is inspired by **CoALA: Cognitive Architectures for Language Agents** (Sumers et al., 2023). CoALA provides a conceptual framework for understanding language agents through memory, decision-making, and action. It is a research framework, not a software specification that this package implements in full.

This project translates selected CoALA ideas into a modular memory-management library.

**Primary reference:** [Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427).

## 2. Scope and terminology

The package focuses on the memory-management layer of an agent. It does not provide an LLM, a complete agent runtime, a planning engine, or an external tool-execution framework.

Use the following distinctions consistently:

- **Cognitive architecture:** A conceptual organization of memory, decision-making, and action in an agent.
- **Memory record:** A structured item retained by the memory system.
- **Memory type:** The category describing the role of a memory.
- **Retrieval:** Selecting memories for a current task or decision.
- **Lifecycle policy:** Rules governing how memory relevance, priority, validity, or retention are managed.
- **Adaptive learning:** Updating a model or policy using feedback.
- **Consolidation:** Deriving more general knowledge from one or more experiences.
- **Unlearning:** Removing or correcting information so it no longer improperly influences future behaviour.

Do not use these terms interchangeably.

## 3. The four memory types

CoALA distinguishes four broad memory categories. They describe different kinds of information, not merely different database tables.

### 3.1 Working memory

Working memory contains information currently needed for an active task.

Examples:

- Current task objective and constraints.
- Active conversation state.
- Intermediate observations.
- Current plan and pending actions.
- Context retrieved for the task.

Typical characteristics:

- Task-dependent and frequently updated.
- Often short-lived.
- May be cleared or archived when a task finishes.
- Should prioritize immediate usefulness over long-term retention.

Working memory should not become an unfiltered copy of the entire conversation history.

### 3.2 Episodic memory

Episodic memory represents particular events and experiences.

Examples:

- A previous interaction.
- A tool call and its outcome.
- A completed task.
- A failed execution and the observed cause.
- User feedback associated with an event.

An episodic record should preserve useful context about what happened. Where appropriate, that can include the task, circumstances, action, outcome, timestamp, and source.

Typical characteristics:

- Experience-oriented and context-dependent.
- Can be useful for recalling similar situations.
- Recency may affect retrieval priority, but age alone does not determine value.
- Important experiences may remain useful for a long time.

### 3.3 Semantic memory

Semantic memory represents generalized knowledge, facts, concepts, and relationships.

Examples:

- A verified fact about a project.
- A programming concept.
- A generalized lesson derived from several experiences.
- A stable user preference, when appropriately established.
- A relationship between concepts.

Semantic memory is not simply an episodic record with a different label. It represents knowledge that can be used beyond the specific event from which it may have originated.

Typical characteristics:

- Generalized and reusable.
- Often relatively stable.
- Should be corrected or superseded when reliable evidence changes.
- Should not lose priority solely because time has passed.

### 3.4 Procedural memory

Procedural memory represents how to perform a task.

Examples:

- A validated workflow.
- A sequence of steps for using a tool.
- A debugging method.
- A reusable skill or strategy.
- An operational procedure with known preconditions.

Typical characteristics:

- Action-oriented and reusable.
- May be context-specific.
- Should be revised when execution evidence or environmental changes justify revision.
- Should not decay merely because it is old.

A procedure that worked in one environment should not automatically be generalized to every environment.

## 4. Memory types are not interchangeable

| Type | Main question | Example | Default lifecycle consideration |
|---|---|---|---|
| Working | What is relevant now? | Active task state | Task-dependent cleanup |
| Episodic | What happened? | Previous deployment failure | Context, importance, recency |
| Semantic | What is known? | Verified deployment requirement | Stable until evidence changes |
| Procedural | How is it done? | Validated deployment workflow | Stable until evidence or environment changes |

A contributor changing classification, retrieval, or lifecycle behaviour must consider the intended memory type.

## 5. Memory, decision-making, and action

CoALA discusses language agents in terms of memory, decision-making, and action.

At a conceptual level:

- **Memory** provides information that may be relevant to the agent.
- **Decision-making** determines what the agent should do next.
- **Action** changes internal state or interacts with the environment.

CoALA distinguishes internal operations, such as retrieving or learning from memory, from external actions, such as interacting with tools or an environment.

Memory on Steroids provides memory-related capabilities that an agent can use within this broader loop. It does not own the agent's complete reasoning or action-selection process.

## 6. Experience and knowledge

An agent can retain an experience without having learned a general lesson from it.

For example:

1. A deployment fails because a required environment variable is missing.
2. The failure is recorded as an episodic memory.
3. Similar failures are observed in other deployments.
4. The system identifies a supported general pattern.
5. A semantic memory may be created: required environment variables should be checked before deployment.

The derived knowledge should retain provenance where the implementation supports it. A contributor should not assume that repetition alone proves a general rule.

## 7. Adaptability and self-improvement

An adaptive agent can change aspects of its future behaviour in response to feedback or new evidence.

This does not necessarily require changing the underlying LLM weights. Adaptation may occur through changes to:

- Memory priority models.
- Retrieval policies.
- Stored knowledge.
- Validated procedures.
- Agent configuration.

Self-improvement must be evaluated. A model-generated explanation that a change is better is not sufficient evidence that the change improved performance.

Prefer measurable outcomes, external checks, reproducible tests, and rollback paths.

## 8. Architectural principles for contributors

1. Keep the four memory categories conceptually distinct.
2. Do not assume all memories need the same retention or ranking policy.
3. Do not equate age with irrelevance or invalidity.
4. Preserve context and provenance when the data model supports them.
5. Treat observations, generalizations, and validated procedures as different levels of evidence.
6. Do not automatically promote every experience into semantic or procedural memory.
7. Make learning and adaptation observable and testable.
8. Keep memory management independent of any specific LLM or agent framework.
9. Do not present planned capabilities as implemented features.
10. Discuss significant changes to public interfaces and lifecycle semantics before implementation.

## 9. References

- Sumers et al. (2023), [Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427).
- Yao et al. (2022), [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629).
- Park et al. (2023), [Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442).
