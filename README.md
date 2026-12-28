# Memory on Steroids

<p align="center">
  <img src="assets/banner.png" alt="memory-on-steroids" width="700">
</p>

<p align="center">
  <a href="https://pypi.org/project/memory-on-steroids/">
    <img src="https://img.shields.io/pypi/v/memory-on-steroids" alt="PyPI">
  </a>
  <a href="https://pypi.org/project/memory-on-steroids/">
    <img src="https://img.shields.io/pypi/pyversions/memory-on-steroids" alt="Python">
  </a>
  <a href="https://github.com/rahul-1729/memory-on-steroids/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License">
  </a>
</p>

<p align="center">
  <strong>A modular, framework-agnostic memory management library for AI agents.</strong>
</p>

<p align="center">
  Organize memories. Learn from feedback. Adapt over time.
</p>

---

## What is Memory on Steroids?

Memory on Steroids is a modular Python library for managing memory in AI agents.

Inspired by the [CoALA (Cognitive Architectures for Language Agents)](https://arxiv.org/abs/2309.02427) framework, it provides a structured approach to storing, organizing, retrieving, and managing memories across four cognitive categories:

- **Working Memory:** Information relevant to the agent's current task.
- **Episodic Memory:** Experiences, interactions, and events from the past.
- **Semantic Memory:** Generalized knowledge, facts, and concepts.
- **Procedural Memory:** Reusable skills, workflows, and methods.

Beyond memory storage, Memory on Steroids explores lifecycle-aware retrieval and feedback-driven adaptive learning.

The objective is to move beyond treating memory as a collection of embeddings and provide a modular foundation for building agents that can retain knowledge, recall experiences, and improve their memory prioritization through feedback.

It is **framework-agnostic**. You can use it with LangChain, LlamaIndex, custom agent architectures, or directly with your own Python applications.

It does not require a particular LLM provider or vector database.

## Features

- **Four memory types** — Working, Episodic, Semantic, and Procedural.
- **Pluggable storage** — In-memory backend included; implement the `MemoryStore` interface to integrate your own storage backend.
- **Structured retrieval** — Filter memories by type, source, metadata, and time range.
- **Rank fusion** — Combine relevance and lifecycle rankings using Reciprocal Rank Fusion (RRF).
- **Lifecycle management** — Exponential and hybrid decay strategies with configurable rates.
- **Adaptive learning** — Online logistic-regression model that learns memory priority from feedback, with cold-start handling.
- **Persistent adaptive state** — Save and restore adaptive models using JSON or SQLite backends.
- **Framework agnostic** — No dependency on LangChain, LlamaIndex, or a specific LLM provider.
- **Zero runtime dependencies** — Built using Python's standard library.

---

## Installation

Requires **Python 3.12 or later**.

Install directly from PyPI:

```bash
pip install memory-on-steroids
```

Install a specific release:

```bash
pip install memory-on-steroids==0.1.0
```

Verify the installation:

```bash
python -c "import memory_on_steroids; print('Memory on Steroids installed successfully!')"
```

PyPI: [https://pypi.org/project/memory-on-steroids/](https://pypi.org/project/memory-on-steroids/)

---

# Getting Started

This section demonstrates how to use Memory on Steroids, starting with basic memory operations and moving towards lifecycle-aware retrieval and adaptive learning.

## 1. Store and Retrieve Memories

Start by creating an in-memory store.

```python
from memory_on_steroids.models import Memory
from memory_on_steroids.storage.in_memory import InMemoryStore
from memory_on_steroids.types import MemoryType

# Initialize the memory store
store = InMemoryStore()

# Create a memory
memory = Memory(
    content="The user prefers dark mode.",
    memory_type=MemoryType.SEMANTIC,
    importance=0.8,
    source="settings",
)

# Store the memory
store.add(memory)

# Retrieve the memory using its ID
retrieved = store.get(memory.id)

print(retrieved.content)
```

**Output:**

```text
The user prefers dark mode.
```

### Understanding the Memory object

A `Memory` represents an individual piece of information stored by the agent.

| Field         | Description                                                   |
| ------------- | ------------------------------------------------------------- |
| `content`     | The actual information being stored.                          |
| `memory_type` | Cognitive category of the memory.                             |
| `importance`  | Importance assigned to the memory.                            |
| `source`      | Origin of the memory.                                         |
| `id`          | Unique memory identifier.                                     |
| `metadata`    | Additional structured information associated with the memory. |

The memory model also supports timestamps and other associated information.

## 2. Working with Different Memory Types

Memory on Steroids provides four memory categories.

```python
from memory_on_steroids.models import Memory
from memory_on_steroids.types import MemoryType

working_memory = Memory(
    content="Currently debugging the authentication module.",
    memory_type=MemoryType.WORKING,
    importance=0.9,
    source="current_task",
)

episodic_memory = Memory(
    content="The previous deployment failed because an environment variable was missing.",
    memory_type=MemoryType.EPISODIC,
    importance=0.8,
    source="deployment_history",
)

semantic_memory = Memory(
    content="Environment variables should be configured before deployment.",
    memory_type=MemoryType.SEMANTIC,
    importance=0.95,
    source="learned_knowledge",
)

procedural_memory = Memory(
    content="Check environment variables before running a production deployment.",
    memory_type=MemoryType.PROCEDURAL,
    importance=0.9,
    source="deployment_workflow",
)
```

Each category represents a different kind of information.

| Type         | Use case                                  |
| ------------ | ----------------------------------------- |
| `WORKING`    | Current task context and temporary state. |
| `EPISODIC`   | Previous experiences and interactions.    |
| `SEMANTIC`   | Generalized knowledge and facts.          |
| `PROCEDURAL` | Reusable methods and workflows.           |

The categorization allows applications to retrieve and manage different kinds of memories independently.

## 3. Search Memories with Filters

Memory on Steroids provides structured memory queries through `MemoryQuery`.

You can filter memories by:

- Memory type.
- Source.
- Metadata.
- Creation time.
- Time ranges.
- Pagination using offset and limit.

Example:

```python
from memory_on_steroids.models import MemoryQuery
from memory_on_steroids.types import MemoryType

query = MemoryQuery(
    memory_type=MemoryType.EPISODIC,
    source="conversation",
)

results = store.search(query)

for memory in results:
    print(memory.content)
```

You can also use time-based filters:

```python
query = MemoryQuery(
    memory_type=MemoryType.EPISODIC,
    created_after=start_time,
    created_before=end_time,
    offset=0,
    limit=10,
)

results = store.search(query)
```

This allows an agent to retrieve specific experiences without loading its entire memory collection.

## 4. Retrieval with Lifecycle Scoring

Storing memories is only one part of memory management.

An agent also needs to determine which memories should receive priority during retrieval.

Memory on Steroids provides a lifecycle engine that supports configurable decay strategies.

Currently supported strategies include:

- Exponential decay.
- Hybrid decay.

Example:

```python
from memory_on_steroids.config import MemoryConfig
from memory_on_steroids.lifecycle.engine import LifecycleEngine
from memory_on_steroids.retrieval.engine import RetrievalEngine
from memory_on_steroids.types import MemoryType, DecayStrategy

# Configure lifecycle management
config = MemoryConfig(
    decay_strategy=DecayStrategy.HYBRID,
    default_decay_rate=0.1,
)

# Initialize lifecycle engine
lifecycle = LifecycleEngine(config)

# Initialize retrieval engine
engine = RetrievalEngine(
    store,
    lifecycle_engine=lifecycle,
)

# Retrieve the top five episodic memories
top_memories = engine.retrieve(
    memory_type=MemoryType.EPISODIC,
    limit=5,
)

for memory in top_memories:
    print(memory.content)
```

The retrieval engine integrates lifecycle scoring into memory retrieval.

The intention is to make memory prioritization more sophisticated than simple similarity-based retrieval.

**Note:** Decay parameters should be configured according to the memory category and application requirements. Time-based decay is not necessarily appropriate for every kind of knowledge.

## 5. Adaptive Learning from Feedback

One of the important capabilities of Memory on Steroids is feedback-driven adaptive learning.

Instead of relying entirely on static importance values, the adaptive learning component can learn memory-priority patterns from feedback.

For example, an agent may receive feedback indicating that a particular memory was highly relevant to a previous task.

This feedback can be used to update the adaptive model.

### Example

```python
from datetime import datetime, UTC

from memory_on_steroids.adaptive.coordinator import (
    AdaptiveLearningCoordinator,
)
from memory_on_steroids.adaptive.features import AdaptiveFeatureExtractor
from memory_on_steroids.adaptive.learner import AdaptiveLearner
from memory_on_steroids.adaptive.state.json import JsonAdaptiveStateStore

from memory_on_steroids.models import AdaptiveFeedback
from memory_on_steroids.types.feedback_source import FeedbackSource

# Initialize adaptive learning coordinator
coordinator = AdaptiveLearningCoordinator(
    learner=AdaptiveLearner(),
    feature_extractor=AdaptiveFeatureExtractor(),
    state_store=JsonAdaptiveStateStore("adaptive_state.json"),
)

# Create feedback for a memory
feedback = AdaptiveFeedback(
    memory_id=memory.id,
    relevance_score=0.9,
    source=FeedbackSource.EXPLICIT_USER,
)

# Update the adaptive model
updated_model = coordinator.learn(
    memory,
    feedback,
    agent_id="agent-1",
    now=datetime.now(UTC),
    decay_rate=0.1,
)

print("Adaptive model updated successfully.")
```

### How adaptive learning works

At a high level:

1. An agent retrieves and uses a memory.
2. The application receives feedback about its relevance.
3. Feedback is represented using `AdaptiveFeedback`.
4. The feature extractor generates features for learning.
5. The adaptive learner updates its model.
6. The updated adaptive state can be persisted for future use.

The adaptive learner uses online logistic regression to learn memory-priority patterns.

It also includes cold-start handling for situations where limited feedback is available.

### Persistent adaptive state

The adaptive state can be saved and restored using supported persistence backends.

Available state implementations include:

- In-memory state.
- JSON state.
- SQLite state.

For example:

```python
from memory_on_steroids.adaptive.state.json import JsonAdaptiveStateStore

state_store = JsonAdaptiveStateStore("adaptive_state.json")
```

**Important:** Adaptive-state persistence and memory-record persistence are separate concerns. The JSON and SQLite adaptive-state backends persist the learning model's state; they do not automatically persist the records held by `InMemoryStore`.

---

# Using Memory on Steroids in an AI Agent

Memory on Steroids is designed to work as a memory-management layer within an agent architecture.

It does not provide an LLM, reasoning engine, agent executor, or tool-calling framework. You integrate it with the components of your existing agent.

A typical integration looks like this:

```text
                 USER INPUT
                     |
                     v
              +-------------+
              |  AI AGENT   |
              |   (LLM)     |
              +-------------+
                     |
                     v
              +-------------+
              |   MEMORY    |
              | ON STEROIDS |
              +-------------+
                     |
          +----------+----------+
          |          |          |
          v          v          v
       Working   Episodic   Semantic
       Memory     Memory    Memory
                     |
                     v
               RETRIEVAL
                     |
                     v
              AGENT REASONING
                     |
                     v
               TOOL / ACTION
                     |
                     v
               OBSERVATION
                     |
                     v
                 FEEDBACK
                     |
                     v
              ADAPTIVE LEARNING
```

## Integration workflow

A typical application can follow these steps:

**Step 1: Initialize memory**

Create a memory store and the required retrieval components.

**Step 2: Retrieve relevant memories**

When a user sends a request, identify the relevant memory categories and retrieve matching information.

**Step 3: Provide context to the LLM**

Pass retrieved memories as context to your LLM or agent.

**Step 4: Execute the task**

Let the agent reason, call tools, and execute the requested operation.

**Step 5: Store new experiences**

Store relevant observations and task outcomes as memories.

**Step 6: Collect feedback**

Capture explicit or application-generated feedback about memory relevance.

**Step 7: Update adaptive state**

Use the adaptive learning component to improve future memory prioritization.

This creates a feedback loop in which previous interactions can influence future agent behaviour.

---

# Architecture

The project follows a modular architecture.

```text
memory-on-steroids/
│
├── models/
│   └── Memory, MemoryQuery, AdaptiveModel, AdaptiveFeedback
│
├── types/
│   └── MemoryType, DecayStrategy, FeedbackSource
│
├── storage/
│   └── MemoryStore interface
│       └── InMemoryStore
│
├── retrieval/
│   ├── RetrievalEngine
│   ├── RankFusion
│   └── MemoryRanker interface
│
├── lifecycle/
│   └── LifecycleEngine
│       ├── Exponential decay
│       └── Hybrid decay
│
├── adaptive/
│   ├── AdaptiveStrategy
│   ├── AdaptiveLearner
│   ├── AdaptiveFeatureExtractor
│   ├── AdaptiveLearningCoordinator
│   │
│   └── state/
│       ├── In-memory state
│       ├── JSON state
│       └── SQLite state
│
└── config.py
```

## Architecture components

| Component      | Responsibility                                                                |
| -------------- | ----------------------------------------------------------------------------- |
| Models         | Defines memory and adaptive-learning data structures.                         |
| Types          | Provides enums for memory categories, decay strategies, and feedback sources. |
| Storage        | Defines storage abstractions and the in-memory implementation.                |
| Retrieval      | Handles memory retrieval, ranking, and rank fusion.                           |
| Lifecycle      | Provides configurable memory lifecycle strategies.                            |
| Adaptive       | Implements feedback-driven adaptive learning.                                 |
| Adaptive State | Persists and restores adaptive model state.                                   |
| Configuration  | Centralizes memory configuration.                                             |

## Pluggable Storage

The library includes an `InMemoryStore` implementation and a `MemoryStore` abstraction.

This makes it possible to build custom storage backends without coupling the entire agent architecture to one database.

For example, you can implement a custom backend using:

- PostgreSQL.
- SQLite.
- Redis.
- MongoDB.
- Vector databases.
- Hybrid storage systems.

These integrations require implementing the storage interface; they are not bundled as built-in memory-record backends in the current release.

---

# Design Philosophy

Memory on Steroids is inspired by the CoALA cognitive architecture.

A key idea behind this approach is that different types of memory serve different purposes and should not necessarily be managed using identical policies.

For example:

| Memory type | Retention consideration                                                                                 |
| ----------- | ------------------------------------------------------------------------------------------------------- |
| Working     | Temporary and task-dependent.                                                                           |
| Episodic    | Relevance, importance, and recency can influence retrieval.                                             |
| Semantic    | Generalized knowledge should remain stable unless evidence warrants an update.                          |
| Procedural  | Validated procedures should remain reusable until circumstances or execution evidence justify revision. |

Memory management should consider more than the age of a memory.

Relevance, importance, validity, context, and feedback are also important.

The long-term direction is to explore memory systems that can adapt their retrieval and prioritization behaviour through experience.

---

# Roadmap

The project is under active development.

Potential areas of continued development include:

- [ ] Expanded persistent memory-record storage backends.
- [ ] More advanced retrieval and ranking strategies.
- [ ] Improved memory lifecycle policies.
- [ ] Category-aware retention and decay.
- [ ] Episodic-to-semantic memory consolidation.
- [ ] Memory contradiction detection and resolution.
- [ ] Temporal knowledge management.
- [ ] Controlled forgetting and unlearning.
- [ ] More advanced feedback-driven adaptation.
- [ ] Agent framework integrations.
- [ ] Memory evaluation and benchmarking.

The roadmap represents development directions, not features that are necessarily available in the current release.

---

# Project Status

**Current release: `0.1.0`**

Memory on Steroids is published on PyPI and available for installation.

The core API includes:

- Memory models and memory categories.
- Storage abstractions.
- In-memory memory storage.
- CRUD operations.
- Structured memory queries.
- Modular retrieval.
- Lifecycle scoring.
- Adaptive learning from feedback.
- Adaptive-state persistence.

The project is in early development. APIs and functionality may evolve between releases.

---

# Contributing

Contributions, suggestions, and discussions are welcome.

If you are interested in:

- Agent memory architectures.
- Cognitive architectures for language agents.
- Adaptive retrieval.
- Memory lifecycle management.
- Self-improving agents.
- Persistent memory systems.

Feel free to open an issue or submit a pull request.

**GitHub:** [https://github.com/rahul-1729/memory-on-steroids](https://github.com/rahul-1729/memory-on-steroids)

---

# License

This project is licensed under the MIT License.

See [LICENSE](LICENSE) for details.

---

# References

1. **Cognitive Architectures for Language Agents (CoALA)**
   Sumers et al.
   [https://arxiv.org/abs/2309.02427](https://arxiv.org/abs/2309.02427)

2. **ReAct: Synergizing Reasoning and Acting in Language Models**
   [https://arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629)

3. **Generative Agents: Interactive Simulacra of Human Behavior**
   [https://arxiv.org/abs/2304.03442](https://arxiv.org/abs/2304.03442)

## Documentation

The documentation is organized to help users and contributors understand both the package and the architectural ideas behind it.

- [Cognitive Architecture](docs/COGNITIVE_ARCHITECTURE.md) — CoALA foundations and the four memory types.
- [Software Architecture](docs/ARCHITECTURE.md) — package modules and responsibilities.
- [Memory Lifecycle](docs/MEMORY_LIFECYCLE.md) — extraction, classification, retrieval, retention, consolidation, and forgetting.
- [Adaptive Learning](docs/ADAPTIVE_LEARNING.md) — feedback-driven learning and adaptive-state persistence.
- [Design Decisions](docs/DESIGN_DECISIONS.md) — architectural principles and constraints.
- [Roadmap](docs/ROADMAP.md) — current capabilities and planned development.
- [Contributing](CONTRIBUTING.md) — development setup and contribution guidelines.



---

<p align="center">
  <strong>Memory on Steroids</strong>
  <br>
  Building better memory systems for adaptive AI agents.
  <br><br>
  <a href="https://pypi.org/project/memory-on-steroids/">PyPI</a> ·
  <a href="https://github.com/rahul-1729/memory-on-steroids">GitHub</a> ·
  <a href="https://arxiv.org/abs/2309.02427">CoALA Research</a>
</p>
