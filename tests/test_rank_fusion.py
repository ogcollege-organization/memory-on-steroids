import pytest

from memory_on_steroids.models import Memory
from memory_on_steroids.retrieval.fusion import RankFusion
from memory_on_steroids.types import MemoryType


@pytest.fixture
def fusion():
    return RankFusion()


@pytest.fixture
def memories():
    return [
        Memory(
            id="1",
            content="Memory one",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="2",
            content="Memory two",
            memory_type=MemoryType.EPISODIC,
        ),
        Memory(
            id="3",
            content="Memory three",
            memory_type=MemoryType.EPISODIC,
        ),
    ]


# --------------------------------------------------
# Constructor tests
# --------------------------------------------------

def test_constructor_uses_default_k():
    fusion = RankFusion()
    assert fusion.k == 60


@pytest.mark.parametrize("k", [0, 1, 10, 60, 100])
def test_constructor_accepts_valid_k(k):
    fusion = RankFusion(k=k)
    assert fusion.k == k


@pytest.mark.parametrize("k", [-1, -10])
def test_constructor_rejects_negative_k(k):
    with pytest.raises(ValueError):
        RankFusion(k=k)


@pytest.mark.parametrize("k", [1.5, "60", None, []])
def test_constructor_rejects_invalid_k_type(k):
    with pytest.raises(TypeError):
        RankFusion(k=k)


def test_constructor_rejects_boolean_k():
    with pytest.raises(TypeError):
        RankFusion(k=True)


# --------------------------------------------------
# Basic fusion tests
# --------------------------------------------------

def test_rank_fusion_combines_two_rankings(fusion, memories):
    ranking_one = [memories[0], memories[1], memories[2]]
    ranking_two = [memories[1], memories[0], memories[2]]

    result = fusion.combine([ranking_one, ranking_two])

    assert result == [memories[0], memories[1], memories[2]]


def test_rank_fusion_combines_three_rankings(fusion, memories):
    ranking_one = [memories[0], memories[1], memories[2]]
    ranking_two = [memories[1], memories[2], memories[0]]
    ranking_three = [memories[2], memories[0], memories[1]]

    result = fusion.combine([
        ranking_one,
        ranking_two,
        ranking_three,
    ])

    assert len(result) == 3
    assert {memory.id for memory in result} == {"1", "2", "3"}


def test_rank_fusion_handles_single_ranking(fusion, memories):
    result = fusion.combine([[memories[0], memories[1], memories[2]]])

    assert result == memories


def test_rank_fusion_handles_empty_rankings(fusion):
    result = fusion.combine([])

    assert result == []


def test_rank_fusion_handles_empty_individual_rankings(fusion, memories):
    result = fusion.combine([
        [],
        [memories[0], memories[1]],
        [],
    ])

    assert result == [memories[0], memories[1]]


def test_rank_fusion_handles_all_empty_rankings(fusion):
    result = fusion.combine([[], [], []])

    assert result == []


# --------------------------------------------------
# RRF mathematical correctness
# --------------------------------------------------

def test_rank_fusion_calculates_rrf_score_correctly(memories):
    fusion = RankFusion(k=60)

    ranking = [memories[0], memories[1], memories[2]]

    result = fusion.combine([ranking])

    # Scores:
    # Memory 1: 1 / 61
    # Memory 2: 1 / 62
    # Memory 3: 1 / 63

    assert result == [memories[0], memories[1], memories[2]]


def test_rank_fusion_combines_scores_from_multiple_rankings(memories):
    fusion = RankFusion(k=60)

    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[1], memories[0]]

    result = fusion.combine([
        ranking_one,
        ranking_two,
    ])

    # Both memories receive:
    # 1/61 + 1/62
    #
    # Their final scores are equal.
    # Stable ordering preserves first-seen order.

    assert result == [memories[0], memories[1]]


def test_rank_fusion_uses_custom_weights(memories):
    fusion = RankFusion(k=60)

    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[1], memories[0]]

    result = fusion.combine(
        rankings=[ranking_one, ranking_two],
        weights=[1.0, 10.0],
    )

    # Memory 1: 1/61 + 10/62
    # Memory 2: 1/62 + 10/61

    score_one = 1.0 / 61 + 10.0 / 62
    score_two = 1.0 / 62 + 10.0 / 61

    expected = (
        [memories[1], memories[0]]
        if score_two > score_one
        else [memories[0], memories[1]]
    )

    assert result == expected


def test_rank_fusion_uses_default_weights(memories):
    fusion = RankFusion(k=60)

    rankings = [
        [memories[0], memories[1]],
        [memories[1], memories[0]],
    ]

    result_default = fusion.combine(rankings)

    result_explicit = fusion.combine(
        rankings,
        weights=[1.0, 1.0],
    )

    assert result_default == result_explicit


def test_rank_fusion_zero_weight_ignores_ranking_contribution(memories):
    fusion = RankFusion(k=60)

    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[1], memories[0]]

    result = fusion.combine(
        rankings=[ranking_one, ranking_two],
        weights=[1.0, 0.0],
    )

    assert result == [memories[0], memories[1]]


# --------------------------------------------------
# Missing memories across rankings
# --------------------------------------------------

def test_rank_fusion_handles_memory_missing_from_one_ranking(
    fusion,
    memories,
):
    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[1], memories[2]]

    result = fusion.combine([
        ranking_one,
        ranking_two,
    ])

    assert len(result) == 3
    assert {memory.id for memory in result} == {"1", "2", "3"}


def test_rank_fusion_returns_original_memory_objects(fusion, memories):
    result = fusion.combine([
        [memories[0], memories[1]],
        [memories[1], memories[2]],
    ])

    original_objects = {id(memory) for memory in memories}
    result_objects = {id(memory) for memory in result}

    assert result_objects.issubset(original_objects)


def test_rank_fusion_does_not_duplicate_memory_across_rankings(
    fusion,
    memories,
):
    result = fusion.combine([
        [memories[0], memories[1]],
        [memories[0], memories[2]],
    ])

    result_ids = [memory.id for memory in result]

    assert len(result_ids) == len(set(result_ids))
    assert len(result_ids) == 3


# --------------------------------------------------
# Duplicate memory validation
# --------------------------------------------------

def test_rank_fusion_rejects_duplicate_memories_in_one_ranking(
    fusion,
    memories,
):
    ranking = [memories[0], memories[1], memories[0]]

    with pytest.raises(ValueError, match="Duplicate memories"):
        fusion.combine([ranking])


def test_rank_fusion_allows_same_memory_across_different_rankings(
    fusion,
    memories,
):
    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[0], memories[2]]

    result = fusion.combine([ranking_one, ranking_two])

    assert len(result) == 3


# --------------------------------------------------
# Ranking input validation
# --------------------------------------------------

def test_rank_fusion_rejects_non_list_rankings(fusion):
    with pytest.raises(TypeError, match="rankings must be a list"):
        fusion.combine("invalid")


def test_rank_fusion_rejects_non_list_individual_ranking(
    fusion,
    memories,
):
    with pytest.raises(TypeError, match="Each ranking must be a list"):
        fusion.combine([
            [memories[0]],
            "invalid",
        ])


def test_rank_fusion_rejects_invalid_memory_objects(fusion):
    with pytest.raises(TypeError, match="Memory instance"):
        fusion.combine([
            ["not a memory"],
        ])


def test_rank_fusion_rejects_non_memory_inside_ranking(
    fusion,
    memories,
):
    with pytest.raises(TypeError):
        fusion.combine([
            [memories[0], "invalid"],
        ])


# --------------------------------------------------
# Weight validation
# --------------------------------------------------

def test_rank_fusion_rejects_non_list_weights(fusion, memories):
    with pytest.raises(TypeError, match="weights must be a list"):
        fusion.combine(
            [[memories[0]]],
            weights=(1.0,),
        )


def test_rank_fusion_rejects_mismatched_weight_count(
    fusion,
    memories,
):
    with pytest.raises(ValueError, match="Number of weights"):
        fusion.combine(
            [
                [memories[0]],
                [memories[1]],
            ],
            weights=[1.0],
        )


@pytest.mark.parametrize("weight", [-1.0, -0.5])
def test_rank_fusion_rejects_negative_weights(fusion, memories, weight):
    with pytest.raises(ValueError, match="non-negative"):
        fusion.combine(
            [[memories[0]]],
            weights=[weight],
        )


@pytest.mark.parametrize("weight", ["1.0", None, []])
def test_rank_fusion_rejects_invalid_weight_type(
    fusion,
    memories,
    weight,
):
    with pytest.raises(TypeError):
        fusion.combine(
            [[memories[0]]],
            weights=[weight],
        )


def test_rank_fusion_rejects_boolean_weight(fusion, memories):
    with pytest.raises(TypeError):
        fusion.combine(
            [[memories[0]]],
            weights=[True],
        )


@pytest.mark.parametrize(
    "weight",
    [
        float("inf"),
        float("-inf"),
        float("nan"),
    ],
)
def test_rank_fusion_rejects_non_finite_weights(
    fusion,
    memories,
    weight,
):
    with pytest.raises(ValueError, match="finite"):
        fusion.combine(
            [[memories[0]]],
            weights=[weight],
        )


# --------------------------------------------------
# Stability tests
# --------------------------------------------------

def test_rank_fusion_preserves_order_for_equal_scores(memories):
    fusion = RankFusion()

    ranking_one = [memories[0], memories[1]]
    ranking_two = [memories[1], memories[0]]

    result = fusion.combine([
        ranking_one,
        ranking_two,
    ])

    assert result == [memories[0], memories[1]]


def test_rank_fusion_preserves_first_seen_order_for_equal_scores(
    fusion,
    memories,
):
    ranking_one = [memories[2], memories[0]]
    ranking_two = [memories[0], memories[2]]

    result = fusion.combine([
        ranking_one,
        ranking_two,
    ])

    assert result == [memories[2], memories[0]]


def test_rank_fusion_handles_many_rankings(fusion, memories):
    rankings = [
        [memories[0], memories[1], memories[2]],
        [memories[1], memories[2], memories[0]],
        [memories[2], memories[0], memories[1]],
        [memories[0], memories[2], memories[1]],
        [memories[1], memories[0], memories[2]],
    ]

    result = fusion.combine(rankings)

    assert len(result) == 3
    assert {memory.id for memory in result} == {"1", "2", "3"}
