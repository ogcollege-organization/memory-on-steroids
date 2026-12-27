
from memory_on_steroids.consolidation import (
    CandidateSelector,
    ConsolidationApplier,
)
from memory_on_steroids.models import ConsolidationResult, Memory
from memory_on_steroids.storage import InMemoryStore
from memory_on_steroids.types import MemoryType


def test_consolidation_lifecycle_end_to_end():
    store = InMemoryStore()

    # 1. Create episodic memories A, B and C.
    memories = [
        Memory(
            id="A",
            content="User works with Python.",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="B",
            content="User builds AI applications.",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="C",
            content="User is learning machine learning.",
            memory_type=MemoryType.EPISODIC,
        ),
    ]

    for memory in memories:
        store.add(memory)

    # 2. Create the applier and selector.
    applier = ConsolidationApplier(store)

    selector = CandidateSelector(
        store,
        consolidated_source_ids_provider=applier.get_consolidated_source_ids,
    )

    # 3. Consolidate A and B.
    first_result = ConsolidationResult(
        content="User works with Python and builds AI applications.",
        source_memory_ids=["A", "B"],
    )

    first_semantic_memory = applier.apply(first_result)

    assert first_semantic_memory.memory_type == MemoryType.SEMANTIC

    # 4. Verify consolidation history.
    assert applier.get_consolidated_source_ids() == {"A", "B"}

    # 5. Exclude previously consolidated memories.
    candidates = selector.select(exclude_consolidated=True)

    assert [memory.id for memory in candidates] == ["C"]

    # 6. Add new episodic memory D.
    memory_d = Memory(
        id="D",
        content="User is developing an AI agent.",
        memory_type=MemoryType.EPISODIC,
    )
    store.add(memory_d)

    # 7. Previously consolidated memories can participate again
    # when exclusion is disabled.
    all_candidates = selector.select(exclude_consolidated=False)

    assert {memory.id for memory in all_candidates} == {
        "A", "B", "C", "D"
    }

    # 8. Re-consolidate A, B and D.
    second_result = ConsolidationResult(
        content="User works with Python and develops AI applications and agents.",
        source_memory_ids=["A", "B", "D"],
    )

    second_semantic_memory = applier.apply(second_result)

    assert first_semantic_memory.id != second_semantic_memory.id
    assert applier.get_consolidated_source_ids() == {"A", "B", "D"}
    assert len(store.list()) == 6
