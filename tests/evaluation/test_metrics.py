import pytest

from memory_on_steroids.evaluation.metrics import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_precision_at_k_with_all_relevant_results():
    retrieved = ["A", "B", "C"]
    relevant = {"A", "B", "C"}

    assert precision_at_k(retrieved, relevant, k=3) == 1.0


def test_precision_at_k_with_partially_relevant_results():
    retrieved = ["A", "B", "C", "D"]
    relevant = {"A", "C", "E"}

    assert precision_at_k(retrieved, relevant, k=3) == pytest.approx(2 / 3)


def test_precision_at_k_with_no_relevant_results():
    retrieved = ["A", "B", "C"]
    relevant = {"D", "E"}

    assert precision_at_k(retrieved, relevant, k=3) == 0.0


def test_precision_at_k_when_fewer_results_than_k():
    retrieved = ["A", "B"]
    relevant = {"A", "B", "C"}

    assert precision_at_k(retrieved, relevant, k=5) == pytest.approx(2 / 5)


def test_precision_at_k_rejects_non_positive_k():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        precision_at_k(["A"], {"A"}, k=0)


def test_precision_at_k_rejects_boolean_k():
    with pytest.raises(TypeError, match="k must be an integer"):
        precision_at_k(["A"], {"A"}, k=True)


def test_recall_at_k_with_all_relevant_results():
    retrieved = ["A", "B", "C"]
    relevant = {"A", "B", "C"}

    assert recall_at_k(retrieved, relevant, k=3) == 1.0


def test_recall_at_k_with_partially_relevant_results():
    retrieved = ["A", "B", "C", "D"]
    relevant = {"A", "C", "E"}

    assert recall_at_k(retrieved, relevant, k=3) == pytest.approx(2 / 3)


def test_recall_at_k_with_no_relevant_results():
    retrieved = ["A", "B", "C"]
    relevant = {"D", "E"}

    assert recall_at_k(retrieved, relevant, k=3) == 0.0


def test_recall_at_k_when_fewer_results_than_k():
    retrieved = ["A", "B"]
    relevant = {"A", "B", "C"}

    assert recall_at_k(retrieved, relevant, k=5) == pytest.approx(2 / 3)


def test_recall_at_k_rejects_non_positive_k():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        recall_at_k(["A"], {"A"}, k=0)


def test_recall_at_k_rejects_boolean_k():
    with pytest.raises(TypeError, match="k must be an integer"):
        recall_at_k(["A"], {"A"}, k=True)

def test_reciprocal_rank_with_relevant_result_at_first_position():
    assert reciprocal_rank(
        ["A", "B", "C"],
        {"A", "C"},
    ) == 1.0


def test_reciprocal_rank_with_relevant_result_at_third_position():
    assert reciprocal_rank(
        ["A", "B", "C", "D"],
        {"C", "D"},
    ) == pytest.approx(1 / 3)


def test_reciprocal_rank_with_no_relevant_result():
    assert reciprocal_rank(
        ["A", "B", "C"],
        {"D", "E"},
    ) == 0.0


def test_reciprocal_rank_with_empty_retrieved_results():
    assert reciprocal_rank([], {"A", "B"}) == 0.0


def test_reciprocal_rank_uses_first_relevant_result():
    assert reciprocal_rank(
        ["A", "B", "C", "D"],
        {"C", "D"},
    ) == pytest.approx(1 / 3)

def test_ndcg_at_k_with_ideal_ranking():
    assert ndcg_at_k(
        ["A", "B", "C"],
        {"A", "B", "C"},
        k=3,
    ) == pytest.approx(1.0)


def test_ndcg_at_k_with_partially_relevant_ranking():
    score = ndcg_at_k(
        ["A", "B", "C"],
        {"A", "C"},
        k=3,
    )

    assert 0.0 < score < 1.0


def test_ndcg_at_k_with_no_relevant_results():
    assert ndcg_at_k(
        ["A", "B", "C"],
        {"D", "E"},
        k=3,
    ) == 0.0


def test_ndcg_at_k_when_fewer_results_than_k():
    assert ndcg_at_k(
        ["A"],
        {"A", "B"},
        k=5,
    ) == pytest.approx(1.0 / (1.0 + 1.0 / 1.5849625007))


def test_ndcg_at_k_rejects_non_positive_k():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        ndcg_at_k(["A"], {"A"}, k=0)


def test_ndcg_at_k_rejects_boolean_k():
    with pytest.raises(TypeError, match="k must be an integer"):
        ndcg_at_k(["A"], {"A"}, k=True)


def test_ndcg_at_k_returns_one_for_perfect_ranking():
    retrieved_ids = ["memory-1", "memory-2", "memory-3"]
    relevant_ids = {"memory-1", "memory-2"}

    result = ndcg_at_k(retrieved_ids, relevant_ids, k=3)

    assert result == 1.0


def test_ndcg_at_k_penalizes_relevant_memories_at_lower_positions():
    retrieved_ids = ["memory-3", "memory-1", "memory-2"]
    relevant_ids = {"memory-1", "memory-2"}

    result = ndcg_at_k(retrieved_ids, relevant_ids, k=3)

    assert 0.0 < result < 1.0


def test_ndcg_at_k_returns_zero_when_no_relevant_memories_are_retrieved():
    retrieved_ids = ["memory-3", "memory-4"]
    relevant_ids = {"memory-1", "memory-2"}

    result = ndcg_at_k(retrieved_ids, relevant_ids, k=3)

    assert result == 0.0
