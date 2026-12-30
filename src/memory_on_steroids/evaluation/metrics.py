import math


def precision_at_k(
        retrieved_ids: list[str],
        relevant_ids: list[str],
        k: int,
) -> float:
    """Calculate Precision@K."""

    if isinstance(k, bool) or not isinstance(k,int):
        raise TypeError("k must be an integer")

    if k <= 0:
        raise ValueError("k must be a positive integer")

    top_k = retrieved_ids[:k]

    relevant_count = sum(
        1 for memory_id in top_k if memory_id in relevant_ids
    )

    return relevant_count / k

def recall_at_k(
        retrieved_ids: list[str],
        relevant_ids: set[str] | frozenset[str],
        k: int,
) -> float:
    """Calculate Recall@K."""

    if isinstance(k,bool) or not isinstance(k,int):
        raise TypeError("k must be an integer")

    if k <= 0:
        raise ValueError("k must be a positive integer")

    top_k = retrieved_ids[:k]

    relevant_count = sum(
        1 for memory_id in top_k if memory_id in relevant_ids
    )

    return relevant_count / len(relevant_ids)

def reciprocal_rank(
        retrieved_ids: list[str],
        relevant_ids: set[str] | frozenset[str],
) -> float:
    """Calculate reciprocal rank for a single query."""

    for rank, memory_id in enumerate(retrieved_ids, start=1):
        if memory_id in relevant_ids:
            return 1.0/rank

    return 0.0

def ndcg_at_k(
        retrieved_ids: list[str],
        relevant_ids: set[str] | frozenset[str],
        k: int
) -> float:
    """Calculate Normalized Discounted Cumulative Gain at K."""

    if isinstance(k, bool) or not isinstance(k,int):
        raise TypeError("k must be an integer")

    if k <= 0:
        raise ValueError("k must be a positive integer")

    top_k = retrieved_ids[:k]

    dcg = sum(
        1.0/math.log2(rank+1)
        for rank, memory_id in enumerate(top_k,start=1)
        if memory_id in relevant_ids
    )

    ideal_relevant_count = min(len(relevant_ids),k)

    idcg = sum(
        1.0/math.log2(rank+1)
        for rank in range(1,ideal_relevant_count+1)
    )

    if idcg == 0:
        return 0.0

    return dcg/idcg

