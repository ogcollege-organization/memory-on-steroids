
from unittest.mock import Mock

import pytest

from memory_on_steroids.consolidation.batch import ConsolidationBatchResult
from memory_on_steroids.consolidation.engine import ConsolidationEngine
from memory_on_steroids.consolidation.models import GroupingResult
from memory_on_steroids.models import Memory
from memory_on_steroids.models.consolidation import ConsolidationResult
from memory_on_steroids.types import MemoryType


@pytest.fixture
def memories():
    return [
        Memory(
            id="mem_1",
            content="User prefers Python.",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="mem_2",
            content="User is building an AI agent.",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="mem_3",
            content="User uses PostgreSQL.",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="mem_4",
            content="User is learning machine learning.",
            memory_type=MemoryType.EPISODIC,
        ),
    ]


@pytest.fixture
def candidate_selector(memories):
    selector = Mock()
    selector.select.return_value = memories
    return selector


@pytest.fixture
def memory_grouper():
    return Mock()


@pytest.fixture
def consolidation_provider():
    return Mock()


@pytest.fixture
def engine(candidate_selector, memory_grouper, consolidation_provider):
    return ConsolidationEngine(
        candidate_selector=candidate_selector,
        memory_grouper=memory_grouper,
        consolidation_provider=consolidation_provider,
    )


def test_empty_candidates(
    engine,
    candidate_selector,
    memory_grouper,
    consolidation_provider,
):
    candidate_selector.select.return_value = []

    result = engine.consolidate()

    assert isinstance(result, ConsolidationBatchResult)
    assert result.results == []
    assert result.ungrouped_memory_ids == []

    memory_grouper.group.assert_not_called()
    consolidation_provider.consolidate.assert_not_called()


def test_successful_consolidation_of_multiple_groups(
    engine,
    memory_grouper,
    consolidation_provider,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[
            ["mem_1", "mem_2"],
            ["mem_3", "mem_4"],
        ],
        ungrouped_memory_ids=[],
    )

    first_result = ConsolidationResult(
        content="User prefers Python and builds AI agents.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    second_result = ConsolidationResult(
        content="User uses PostgreSQL and studies machine learning.",
        source_memory_ids=["mem_3", "mem_4"],
    )

    consolidation_provider.consolidate.side_effect = [
        first_result,
        second_result,
    ]

    result = engine.consolidate()

    assert result.results == [first_result, second_result]
    assert result.ungrouped_memory_ids == []
    assert consolidation_provider.consolidate.call_count == 2


def test_ungrouped_memories_are_preserved(
    engine,
    memory_grouper,
    consolidation_provider,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[["mem_1", "mem_2"]],
        ungrouped_memory_ids=["mem_3", "mem_4"],
    )

    consolidated = ConsolidationResult(
        content="User prefers Python and builds AI agents.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    consolidation_provider.consolidate.return_value = consolidated

    result = engine.consolidate()

    assert result.results == [consolidated]
    assert result.ungrouped_memory_ids == ["mem_3", "mem_4"]
    consolidation_provider.consolidate.assert_called_once()


def test_duplicate_ids_from_grouper_raise_error(
    engine,
    memory_grouper,
):
    memory_grouper.group.return_value = Mock(
        groups=[
            ["mem_1", "mem_2"],
            ["mem_2", "mem_3"],
        ],
        ungrouped_memory_ids=["mem_4"],
    )

    with pytest.raises(ValueError, match="duplicate memory IDs"):
        engine.consolidate()


def test_missing_candidate_ids_raise_error(
    engine,
    memory_grouper,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[["mem_1", "mem_2"]],
        ungrouped_memory_ids=["mem_3"],
    )

    with pytest.raises(ValueError, match="Missing IDs"):
        engine.consolidate()


def test_unexpected_ids_raise_error(
    engine,
    memory_grouper,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[
            ["mem_1", "mem_2", "mem_999"],
        ],
        ungrouped_memory_ids=["mem_3", "mem_4"],
    )

    with pytest.raises(ValueError, match="Unexpected IDs"):
        engine.consolidate()


def test_provider_returning_wrong_type_raises_error(
    engine,
    memory_grouper,
    consolidation_provider,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[["mem_1", "mem_2"]],
        ungrouped_memory_ids=["mem_3", "mem_4"],
    )

    consolidation_provider.consolidate.return_value = "Invalid result"

    with pytest.raises(TypeError, match="must return a"):
        engine.consolidate()


def test_provider_returning_incorrect_provenance_raises_error(
    engine,
    memory_grouper,
    consolidation_provider,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[["mem_1", "mem_2"]],
        ungrouped_memory_ids=["mem_3", "mem_4"],
    )

    consolidation_provider.consolidate.return_value = ConsolidationResult(
        content="Some consolidated knowledge.",
        source_memory_ids=["mem_1", "mem_999"],
    )

    with pytest.raises(ValueError, match="incorrect source_memory_ids"):
        engine.consolidate()


def test_provider_exception_propagates(
    engine,
    memory_grouper,
    consolidation_provider,
):
    memory_grouper.group.return_value = GroupingResult(
        groups=[
            ["mem_1", "mem_2"],
            ["mem_3", "mem_4"],
        ],
        ungrouped_memory_ids=[],
    )

    first_result = ConsolidationResult(
        content="First group consolidated.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    consolidation_provider.consolidate.side_effect = [
        first_result,
        RuntimeError("Provider failed"),
    ]

    with pytest.raises(RuntimeError, match="Provider failed"):
        engine.consolidate()

    assert consolidation_provider.consolidate.call_count == 2


def test_original_memories_remain_unchanged(
    engine,
    memories,
    memory_grouper,
    consolidation_provider,
):
    original_contents = [memory.content for memory in memories]

    memory_grouper.group.return_value = GroupingResult(
        groups=[["mem_1", "mem_2"]],
        ungrouped_memory_ids=["mem_3", "mem_4"],
    )

    consolidation_provider.consolidate.return_value = ConsolidationResult(
        content="Consolidated knowledge.",
        source_memory_ids=["mem_1", "mem_2"],
    )

    engine.consolidate()

    assert [memory.content for memory in memories] == original_contents
