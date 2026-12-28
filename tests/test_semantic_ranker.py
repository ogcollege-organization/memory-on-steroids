import pytest

from memory_on_steroids.models.memory import Memory
from memory_on_steroids.retrieval.embedding import EmbeddingProvider
from memory_on_steroids.retrieval.semantic import SemanticRanker
from memory_on_steroids.types.memory_type import MemoryType


class MockEmbeddingProvider(EmbeddingProvider):
    """Deterministic embedding provider for testing."""

    def __init__(
        self,
        query_embedding: list[float],
        memory_embeddings: list[list[float]],
    ):
        self.query_embedding = query_embedding
        self.memory_embeddings = memory_embeddings
        self.embed_called = False
        self.embed_many_called = False

    def embed(self, content: str) -> list[float]:
        self.embed_called = True
        return self.query_embedding

    def embed_many(self, contents: list[str]) -> list[list[float]]:
        self.embed_many_called = True
        return self.memory_embeddings


def create_memories(count: int = 3) -> list[Memory]:
    return [
        Memory(
            content=f"Memory {i}",
            memory_type=MemoryType.EPISODIC,
        )
        for i in range(count)
    ]


# --------------------------------------------------
# Constructor tests
# --------------------------------------------------

def test_constructor_accepts_valid_embedding_provider():
    provider = MockEmbeddingProvider([1.0, 0.0], [])
    ranker = SemanticRanker(provider)

    assert ranker.embedding_provider is provider


def test_constructor_rejects_invalid_embedding_provider():
    with pytest.raises(TypeError):
        SemanticRanker("invalid provider")


# --------------------------------------------------
# Cosine similarity tests
# --------------------------------------------------

def test_cosine_similarity_identical_vectors():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    result = ranker._cosine_similarity(
        [1.0, 0.0],
        [1.0, 0.0],
    )

    assert result == pytest.approx(1.0)


def test_cosine_similarity_opposite_vectors():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    result = ranker._cosine_similarity(
        [1.0, 0.0],
        [-1.0, 0.0],
    )

    assert result == pytest.approx(-1.0)


def test_cosine_similarity_orthogonal_vectors():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    result = ranker._cosine_similarity(
        [1.0, 0.0],
        [0.0, 1.0],
    )

    assert result == pytest.approx(0.0)


def test_cosine_similarity_zero_query_vector():
    ranker = SemanticRanker(
        MockEmbeddingProvider([0.0, 0.0], [])
    )

    result = ranker._cosine_similarity(
        [0.0, 0.0],
        [1.0, 0.0],
    )

    assert result == 0.0


def test_cosine_similarity_zero_memory_vector():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    result = ranker._cosine_similarity(
        [1.0, 0.0],
        [0.0, 0.0],
    )

    assert result == 0.0


def test_cosine_similarity_rejects_dimension_mismatch():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker._cosine_similarity(
            [1.0, 0.0],
            [1.0, 0.0, 0.0],
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_cosine_similarity_rejects_invalid_query_values(invalid_value):
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker._cosine_similarity(
            [invalid_value, 0.0],
            [1.0, 0.0],
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_cosine_similarity_rejects_invalid_memory_values(invalid_value):
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker._cosine_similarity(
            [1.0, 0.0],
            [invalid_value, 0.0],
        )


def test_cosine_similarity_rejects_empty_vectors():
    ranker = SemanticRanker(
        MockEmbeddingProvider([], [])
    )

    with pytest.raises(ValueError):
        ranker._cosine_similarity([], [])


# --------------------------------------------------
# Rank method tests
# --------------------------------------------------

def test_rank_returns_memories_in_descending_similarity_order():
    memories = create_memories(3)

    provider = MockEmbeddingProvider(
        query_embedding=[1.0, 0.0],
        memory_embeddings=[
            [0.0, 1.0],
            [0.8, 0.6],
            [1.0, 0.0],
        ],
    )

    ranker = SemanticRanker(provider)

    result = ranker.rank("machine learning", memories)

    assert result == [
        memories[2],
        memories[1],
        memories[0],
    ]


def test_rank_returns_empty_list_for_empty_memories():
    provider = MockEmbeddingProvider([1.0, 0.0], [])
    ranker = SemanticRanker(provider)

    result = ranker.rank("machine learning", [])

    assert result == []
    assert provider.embed_called is False
    assert provider.embed_many_called is False


def test_rank_rejects_empty_query():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker.rank("", create_memories())


def test_rank_rejects_whitespace_query():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker.rank("   ", create_memories())


def test_rank_rejects_non_string_query():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(ValueError):
        ranker.rank(None, create_memories())


def test_rank_rejects_non_list_memories():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(TypeError):
        ranker.rank("machine learning", None)


def test_rank_rejects_invalid_memory_objects():
    ranker = SemanticRanker(
        MockEmbeddingProvider([1.0, 0.0], [])
    )

    with pytest.raises(TypeError):
        ranker.rank("machine learning", ["not a memory"])


def test_rank_rejects_embedding_count_mismatch():
    memories = create_memories(3)

    provider = MockEmbeddingProvider(
        query_embedding=[1.0, 0.0],
        memory_embeddings=[
            [1.0, 0.0],
            [0.0, 1.0],
        ],
    )

    ranker = SemanticRanker(provider)

    with pytest.raises(ValueError):
        ranker.rank("machine learning", memories)


def test_rank_rejects_query_memory_dimension_mismatch():
    memories = create_memories(1)

    provider = MockEmbeddingProvider(
        query_embedding=[1.0, 0.0],
        memory_embeddings=[[1.0, 0.0, 0.0]],
    )

    ranker = SemanticRanker(provider)

    with pytest.raises(ValueError):
        ranker.rank("machine learning", memories)


def test_rank_preserves_memory_objects():
    memories = create_memories(2)

    provider = MockEmbeddingProvider(
        query_embedding=[1.0, 0.0],
        memory_embeddings=[
            [0.0, 1.0],
            [1.0, 0.0],
        ],
    )

    ranker = SemanticRanker(provider)

    result = ranker.rank("machine learning", memories)

    assert all(
        result_memory is original_memory
        for result_memory in result
        for original_memory in memories
        if result_memory.id == original_memory.id
    )


def test_rank_preserves_original_order_for_equal_scores():
    memories = create_memories(2)

    provider = MockEmbeddingProvider(
        query_embedding=[1.0, 0.0],
        memory_embeddings=[
            [0.0, 1.0],
            [0.0, -1.0],
        ],
    )

    ranker = SemanticRanker(provider)

    result = ranker.rank("machine learning", memories)

    assert result == memories
