
import pytest

from memory_on_steroids.consolidation.batch import ConsolidationBatchResult
from memory_on_steroids.models.consolidation import ConsolidationResult


def create_result(
    source_memory_ids: list[str],
    content: str = "Consolidated knowledge",
) -> ConsolidationResult:
    return ConsolidationResult(
        content=content,
        source_memory_ids=source_memory_ids,
        confidence=0.9,
    )


def test_accepts_valid_batch():
    result_1 = create_result(["memory-1", "memory-2"])
    result_2 = create_result(["memory-3", "memory-4"])

    batch = ConsolidationBatchResult(
        results=[result_1, result_2],
        ungrouped_memory_ids=["memory-5"],
    )

    assert batch.results == [result_1, result_2]
    assert batch.ungrouped_memory_ids == ["memory-5"]


def test_accepts_empty_batch():
    batch = ConsolidationBatchResult(
        results=[],
        ungrouped_memory_ids=[],
    )

    assert batch.results == []
    assert batch.ungrouped_memory_ids == []


def test_accepts_batch_with_only_consolidated_results():
    result = create_result(["memory-1", "memory-2"])

    batch = ConsolidationBatchResult(
        results=[result],
        ungrouped_memory_ids=[],
    )

    assert batch.results == [result]
    assert batch.ungrouped_memory_ids == []


def test_accepts_batch_with_only_ungrouped_memories():
    batch = ConsolidationBatchResult(
        results=[],
        ungrouped_memory_ids=["memory-1", "memory-2"],
    )

    assert batch.results == []
    assert batch.ungrouped_memory_ids == [
        "memory-1",
        "memory-2",
    ]


def test_rejects_non_list_results():
    with pytest.raises(TypeError, match="results must be a list"):
        ConsolidationBatchResult(
            results="invalid",
            ungrouped_memory_ids=[],
        )


def test_rejects_invalid_result_type():
    with pytest.raises(
        TypeError,
        match="every value in results must be a ConsolidationResult",
    ):
        ConsolidationBatchResult(
            results=["invalid result"],
            ungrouped_memory_ids=[],
        )


def test_rejects_non_list_ungrouped_memory_ids():
    with pytest.raises(
        TypeError,
        match="ungrouped_memory_ids must be a list",
    ):
        ConsolidationBatchResult(
            results=[],
            ungrouped_memory_ids="memory-1",
        )


def test_rejects_non_string_ungrouped_memory_id():
    with pytest.raises(
        TypeError,
        match="ungrouped memory IDs must be strings",
    ):
        ConsolidationBatchResult(
            results=[],
            ungrouped_memory_ids=[123],
        )


@pytest.mark.parametrize(
    "memory_id",
    [
        "",
        " ",
        "   ",
    ],
)
def test_rejects_empty_ungrouped_memory_id(memory_id):
    with pytest.raises(
        ValueError,
        match="ungrouped memory IDs cannot be empty",
    ):
        ConsolidationBatchResult(
            results=[],
            ungrouped_memory_ids=[memory_id],
        )


def test_rejects_duplicate_ungrouped_memory_ids():
    with pytest.raises(
        ValueError,
        match="memory IDs cannot appear more than once in a batch",
    ):
        ConsolidationBatchResult(
            results=[],
            ungrouped_memory_ids=["memory-1", "memory-1"],
        )


def test_rejects_duplicate_ids_across_results():
    result_1 = create_result(["memory-1", "memory-2"])
    result_2 = create_result(["memory-2", "memory-3"])

    with pytest.raises(
        ValueError,
        match="memory IDs cannot appear more than once in a batch",
    ):
        ConsolidationBatchResult(
            results=[result_1, result_2],
            ungrouped_memory_ids=[],
        )


def test_rejects_overlap_between_results_and_ungrouped_ids():
    result = create_result(["memory-1", "memory-2"])

    with pytest.raises(
        ValueError,
        match="memory IDs cannot appear more than once in a batch",
    ):
        ConsolidationBatchResult(
            results=[result],
            ungrouped_memory_ids=["memory-2", "memory-3"],
        )


def test_accepts_unique_ids_across_multiple_results_and_ungrouped():
    result_1 = create_result(["memory-1", "memory-2"])
    result_2 = create_result(["memory-3", "memory-4"])

    batch = ConsolidationBatchResult(
        results=[result_1, result_2],
        ungrouped_memory_ids=["memory-5"],
    )

    all_ids = [
        memory_id
        for result in batch.results
        for memory_id in result.source_memory_ids
    ] + batch.ungrouped_memory_ids

    assert len(all_ids) == len(set(all_ids))
    assert len(all_ids) == 5
