import math

import pytest

from memory_on_steroids.consolidation.applier import ConsolidationApplier
from memory_on_steroids.models import Memory
from memory_on_steroids.models.consolidation import ConsolidationResult
from memory_on_steroids.storage.in_memory import InMemoryStore
from memory_on_steroids.types.memory_type import MemoryType


@pytest.fixture
def memory_store():
    return InMemoryStore()


@pytest.fixture
def applier(memory_store):
    return ConsolidationApplier(memory_store)


@pytest.fixture
def consolidation_result():
    return ConsolidationResult(
        content="The user prefers Python for AI development.",
        source_memory_ids=["mem_1", "mem_2"],
        confidence=0.95,
    )


def test_successful_semantic_memory_creation(
    applier,
    consolidation_result,
):
    memory = applier.apply(consolidation_result)

    assert isinstance(memory, Memory)
    assert memory.content == consolidation_result.content
    assert memory.memory_type == MemoryType.SEMANTIC
    assert memory.importance == 0.8
    assert memory.source == "consolidation"


def test_consolidation_metadata_is_preserved(
    applier,
    consolidation_result,
):
    memory = applier.apply(consolidation_result)

    assert memory.metadata["consolidation"]["source_memory_ids"] == [
        "mem_1",
        "mem_2",
    ]
    assert memory.metadata["consolidation"]["confidence"] == 0.95


def test_custom_importance_is_applied(
    applier,
    consolidation_result,
):
    memory = applier.apply(
        consolidation_result,
        importance=0.6,
    )

    assert memory.importance == 0.6


def test_semantic_memory_is_persisted(
    applier,
    memory_store,
    consolidation_result,
):
    memory = applier.apply(consolidation_result)

    stored_memory = memory_store.get(memory.id)

    assert stored_memory is not None
    assert stored_memory.id == memory.id
    assert stored_memory.content == memory.content
    assert stored_memory.memory_type == MemoryType.SEMANTIC


def test_apply_returns_persisted_memory(
    applier,
    memory_store,
    consolidation_result,
):
    returned_memory = applier.apply(consolidation_result)

    stored_memory = memory_store.get(returned_memory.id)

    assert stored_memory == returned_memory


def test_invalid_memory_store_raises_type_error():
    with pytest.raises(TypeError, match="MemoryStore type"):
        ConsolidationApplier(memory_store=object())


def test_invalid_consolidation_result_raises_type_error(applier):
    with pytest.raises(TypeError, match="ConsolidationResult"):
        applier.apply("invalid result")


@pytest.mark.parametrize(
    "importance",
    [
        "0.8",
        None,
        [],
        {},
        True,
        False,
    ],
)
def test_invalid_importance_type_raises_type_error(
    applier,
    consolidation_result,
    importance,
):
    with pytest.raises(TypeError):
        applier.apply(
            consolidation_result,
            importance=importance,
        )


@pytest.mark.parametrize(
    "importance",
    [
        math.nan,
        math.inf,
        -math.inf,
    ],
)
def test_non_finite_importance_raises_value_error(
    applier,
    consolidation_result,
    importance,
):
    with pytest.raises(ValueError, match="finite"):
        applier.apply(
            consolidation_result,
            importance=importance,
        )


@pytest.mark.parametrize(
    "importance",
    [
        -0.1,
        1.1,
        -1,
        2,
    ],
)
def test_importance_outside_range_raises_value_error(
    applier,
    consolidation_result,
    importance,
):
    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        applier.apply(
            consolidation_result,
            importance=importance,
        )


@pytest.mark.parametrize(
    "importance",
    [
        0.0,
        0.5,
        1.0,
        0,
        1,
    ],
)
def test_valid_importance_values_are_accepted(
    applier,
    consolidation_result,
    importance,
):
    memory = applier.apply(
        consolidation_result,
        importance=importance,
    )

    assert memory.importance == importance


def test_original_episodic_memories_remain_unchanged(
    applier,
    memory_store,
):
    original_memories = [
        Memory(
            content="The user works with Python.",
            memory_type=MemoryType.EPISODIC,
            id="mem_1",
        ),
        Memory(
            content="The user is building an AI agent.",
            memory_type=MemoryType.EPISODIC,
            id="mem_2",
        ),
    ]

    for original in original_memories:
        memory_store.add(original)

    original_contents = {
        memory.id: memory.content
        for memory in original_memories
    }

    result = ConsolidationResult(
        content="The user builds AI agents using Python.",
        source_memory_ids=["mem_1", "mem_2"],
        confidence=0.95,
    )

    applier.apply(result)

    for original in original_memories:
        stored = memory_store.get(original.id)

        assert stored is not None
        assert stored.content == original_contents[original.id]
        assert stored.memory_type == MemoryType.EPISODIC


def test_source_memory_ids_are_preserved_even_if_sources_are_missing(
    applier,
    consolidation_result,
):
    memory = applier.apply(consolidation_result)

    assert memory.metadata["consolidation"]["source_memory_ids"] == [
        "mem_1",
        "mem_2",
    ]

def test_apply_same_source_ids_returns_existing_memory():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    result = ConsolidationResult(
        content="Python is a programming language.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    first = applier.apply(result)
    second = applier.apply(result)

    assert first.id == second.id
    assert len(store.list()) == 1


def test_apply_same_source_ids_in_different_order_returns_existing_memory():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    first_result = ConsolidationResult(
        content="Python is a programming language.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    second_result = ConsolidationResult(
        content="Python is a programming language.",
        source_memory_ids=["mem_2", "mem_1"],
    )

    first = applier.apply(first_result)
    second = applier.apply(second_result)

    assert first.id == second.id
    assert len(store.list()) == 1


def test_apply_expanded_source_ids_creates_new_memory():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    first_result = ConsolidationResult(
        content="Python is a programming language.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    second_result = ConsolidationResult(
        content="Python supports object-oriented programming.",
        source_memory_ids=["mem_1", "mem_2", "mem_3"],
    )

    first = applier.apply(first_result)
    second = applier.apply(second_result)

    assert first.id != second.id
    assert len(store.list()) == 2


def test_apply_ignores_malformed_consolidation_metadata():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    malformed_memory = Memory(
        content="Existing semantic memory.",
        memory_type=MemoryType.SEMANTIC,
        source="consolidation",
        metadata={"consolidation": {"source_memory_ids": "invalid"}},
    )
    store.add(malformed_memory)

    result = ConsolidationResult(
        content="New consolidated information.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    created = applier.apply(result)

    assert created.id != malformed_memory.id
    assert len(store.list()) == 2


def test_get_consolidated_source_ids_returns_empty_set():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    result = applier.get_consolidated_source_ids()

    assert result == set()


def test_get_consolidated_source_ids_returns_ids_from_one_consolidation():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    result = ConsolidationResult(
        content="Python is a programming language.",
        source_memory_ids=["mem_1", "mem_2"],
    )
    applier.apply(result)

    source_ids = applier.get_consolidated_source_ids()

    assert source_ids == {"mem_1", "mem_2"}


def test_get_consolidated_source_ids_combines_multiple_consolidations():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    applier.apply(
        ConsolidationResult(
            content="First consolidated knowledge.",
            source_memory_ids=["mem_1", "mem_2"],
        )
    )

    applier.apply(
        ConsolidationResult(
            content="Second consolidated knowledge.",
            source_memory_ids=["mem_3", "mem_4"],
        )
    )

    source_ids = applier.get_consolidated_source_ids()

    assert source_ids == {"mem_1", "mem_2", "mem_3", "mem_4"}


def test_get_consolidated_source_ids_deduplicates_shared_ids():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    applier.apply(
        ConsolidationResult(
            content="First consolidated knowledge.",
            source_memory_ids=["mem_1", "mem_2"],
        )
    )

    applier.apply(
        ConsolidationResult(
            content="Expanded consolidated knowledge.",
            source_memory_ids=["mem_1", "mem_2", "mem_3"],
        )
    )

    source_ids = applier.get_consolidated_source_ids()

    assert source_ids == {"mem_1", "mem_2", "mem_3"}
    assert len(source_ids) == 3


def test_get_consolidated_source_ids_ignores_other_semantic_sources():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    store.add(
        Memory(
            content="Manually added semantic knowledge.",
            memory_type=MemoryType.SEMANTIC,
            source="manual",
            metadata={
                "consolidation": {
                    "source_memory_ids": ["mem_1", "mem_2"]
                }
            },
        )
    )

    source_ids = applier.get_consolidated_source_ids()

    assert source_ids == set()


def test_get_consolidated_source_ids_ignores_malformed_metadata():
    store = InMemoryStore()
    applier = ConsolidationApplier(store)

    malformed_memories = [
        Memory(
            content="Invalid metadata type.",
            memory_type=MemoryType.SEMANTIC,
            source="consolidation",
            metadata={"consolidation": "invalid"},
        ),
        Memory(
            content="Missing source IDs.",
            memory_type=MemoryType.SEMANTIC,
            source="consolidation",
            metadata={"consolidation": {}},
        ),
        Memory(
            content="Invalid source IDs type.",
            memory_type=MemoryType.SEMANTIC,
            source="consolidation",
            metadata={
                "consolidation": {
                    "source_memory_ids": "mem_1"
                }
            },
        ),
        Memory(
            content="Invalid source ID elements.",
            memory_type=MemoryType.SEMANTIC,
            source="consolidation",
            metadata={
                "consolidation": {
                    "source_memory_ids": ["mem_1", "", 123]
                }
            },
        ),
    ]

    for memory in malformed_memories:
        store.add(memory)

    source_ids = applier.get_consolidated_source_ids()

    assert source_ids == set()