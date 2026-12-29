
import math
from collections import Counter

import pytest

from memory_on_steroids.models.memory import Memory
from memory_on_steroids.retrieval.bm25 import BM25Ranker
from memory_on_steroids.types.memory_type import MemoryType

# --------------------------------------------------
# Fixtures
# --------------------------------------------------

@pytest.fixture
def ranker():
    return BM25Ranker()


@pytest.fixture
def sample_memories():
    return [
        Memory(id="1", content="machine learning is useful", memory_type=MemoryType.EPISODIC),
        Memory(id="2", content="deep learning is powerful", memory_type=MemoryType.EPISODIC),
        Memory(id="3", content="machine learning and deep learning", memory_type=MemoryType.EPISODIC),
    ]


# --------------------------------------------------
# Constructor tests
# --------------------------------------------------

@pytest.mark.parametrize("k1", [1.5, 1, 2.0, 0.1])
def test_constructor_accepts_valid_k1(k1):
    ranker = BM25Ranker(k1=k1)
    assert ranker.k1 == k1


@pytest.mark.parametrize("k1", [0, -1, -0.5])
def test_constructor_rejects_non_positive_k1(k1):
    with pytest.raises(ValueError):
        BM25Ranker(k1=k1)


@pytest.mark.parametrize("k1", ["1.5", None, [], True])
def test_constructor_rejects_invalid_k1_type(k1):
    with pytest.raises(TypeError):
        BM25Ranker(k1=k1)


@pytest.mark.parametrize("k1", [float("inf"), float("-inf"), float("nan")])
def test_constructor_rejects_non_finite_k1(k1):
    with pytest.raises(ValueError):
        BM25Ranker(k1=k1)


@pytest.mark.parametrize("b", [0, 0.5, 0.75, 1])
def test_constructor_accepts_valid_b(b):
    ranker = BM25Ranker(b=b)
    assert ranker.b == b


@pytest.mark.parametrize("b", [-0.1, 1.1])
def test_constructor_rejects_out_of_range_b(b):
    with pytest.raises(ValueError):
        BM25Ranker(b=b)


@pytest.mark.parametrize("b", ["0.75", None, [], True])
def test_constructor_rejects_invalid_b_type(b):
    with pytest.raises(TypeError):
        BM25Ranker(b=b)


@pytest.mark.parametrize("b", [float("inf"), float("-inf"), float("nan")])
def test_constructor_rejects_non_finite_b(b):
    with pytest.raises(ValueError):
        BM25Ranker(b=b)


# --------------------------------------------------
# Tokenization tests
# --------------------------------------------------

def test_tokenize_converts_text_to_lowercase(ranker):
    assert ranker._tokenize("Machine Learning") == ["machine", "learning"]


def test_tokenize_removes_punctuation(ranker):
    assert ranker._tokenize("Hello, World!") == ["hello", "world"]


def test_tokenize_handles_numbers(ranker):
    assert ranker._tokenize("Python 3.12") == ["python", "3", "12"]


def test_tokenize_handles_empty_string(ranker):
    assert ranker._tokenize("") == []


def test_tokenize_rejects_non_string(ranker):
    with pytest.raises(TypeError):
        ranker._tokenize(123)


# --------------------------------------------------
# Term frequency tests
# --------------------------------------------------

def test_term_frequency_counts_repeated_terms(ranker):
    tokens = ["machine", "learning", "machine"]
    result = ranker._calculate_term_frequency(tokens)

    assert result == Counter({
        "machine": 2,
        "learning": 1,
    })


def test_term_frequency_handles_empty_tokens(ranker):
    assert ranker._calculate_term_frequency([]) == Counter()


def test_term_frequency_rejects_non_list(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_term_frequency("machine learning")


def test_term_frequency_rejects_non_string_tokens(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_term_frequency(["machine", 123])


# --------------------------------------------------
# Document frequency tests
# --------------------------------------------------

def test_document_frequency_counts_documents_not_occurrences(ranker):
    documents = [
        ["machine", "machine", "learning"],
        ["machine", "learning"],
        ["deep", "learning"],
    ]

    result = ranker._calculate_document_frequency(documents)

    assert result == Counter({
        "machine": 2,
        "learning": 3,
        "deep": 1,
    })


def test_document_frequency_handles_empty_documents(ranker):
    documents = [[], ["machine"], []]

    result = ranker._calculate_document_frequency(documents)

    assert result == Counter({"machine": 1})


def test_document_frequency_handles_no_documents(ranker):
    assert ranker._calculate_document_frequency([]) == Counter()


def test_document_frequency_rejects_invalid_documents(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_document_frequency([
            ["machine"],
            "learning",
        ])


def test_document_frequency_rejects_non_string_tokens(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_document_frequency([
            ["machine", 123],
        ])


# --------------------------------------------------
# Inverse document frequency tests
# --------------------------------------------------

def test_idf_calculation(ranker):
    document_frequency = Counter({
        "machine": 2,
        "learning": 3,
        "deep": 1,
    })

    result = ranker._calculate_inverse_document_frequency(
        document_frequency,
        total_documents=3,
    )

    assert result["machine"] == pytest.approx(
        math.log(1 + (3 - 2 + 0.5) / (2 + 0.5))
    )

    assert result["learning"] == pytest.approx(
        math.log(1 + (3 - 3 + 0.5) / (3 + 0.5))
    )

    assert result["deep"] == pytest.approx(
        math.log(1 + (3 - 1 + 0.5) / (1 + 0.5))
    )


def test_idf_rejects_zero_total_documents(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_inverse_document_frequency(
            Counter(),
            0,
        )


def test_idf_rejects_invalid_total_documents(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_inverse_document_frequency(
            Counter(),
            2.5,
        )


def test_idf_rejects_boolean_total_documents(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_inverse_document_frequency(
            Counter(),
            True,
        )


def test_idf_rejects_invalid_document_frequency_type(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_inverse_document_frequency(
            {"machine": 2},
            3,
        )


def test_idf_rejects_frequency_greater_than_total_documents(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_inverse_document_frequency(
            Counter({"machine": 4}),
            3,
        )


def test_idf_rejects_zero_frequency(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_inverse_document_frequency(
            Counter({"machine": 0}),
            3,
        )


# --------------------------------------------------
# Average document length tests
# --------------------------------------------------

def test_average_document_length(ranker):
    documents = [
        ["machine", "learning"],
        ["deep", "learning", "model"],
        ["AI"],
    ]

    result = ranker._calculate_average_document_length(documents)

    assert result == pytest.approx(2.0)


def test_average_document_length_with_empty_documents(ranker):
    documents = [
        [],
        ["machine", "learning"],
        [],
    ]

    result = ranker._calculate_average_document_length(documents)

    assert result == pytest.approx(2 / 3)


def test_average_document_length_rejects_no_documents(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_average_document_length([])


def test_average_document_length_rejects_invalid_document(ranker):
    with pytest.raises(TypeError):
        ranker._calculate_average_document_length([
            ["machine"],
            "learning",
        ])


# --------------------------------------------------
# Individual BM25 term score tests
# --------------------------------------------------

def test_term_score_calculation(ranker):
    score = ranker._calculate_term_score(
        term_frequency=2,
        inverse_document_frequency=1.5,
        document_length=10,
        average_document_length=10,
    )

    expected = 1.5 * (
        (2 * (1.5 + 1)) /
        (2 + 1.5 * (1 - 0.75 + 0.75 * (10 / 10)))
    )

    assert score == pytest.approx(expected)


def test_term_score_is_zero_when_term_frequency_is_zero(ranker):
    score = ranker._calculate_term_score(
        term_frequency=0,
        inverse_document_frequency=1.5,
        document_length=10,
        average_document_length=10,
    )

    assert score == 0.0


def test_term_score_is_zero_when_idf_is_zero(ranker):
    score = ranker._calculate_term_score(
        term_frequency=2,
        inverse_document_frequency=0.0,
        document_length=10,
        average_document_length=10,
    )

    assert score == 0.0


def test_term_score_rejects_negative_term_frequency(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_term_score(-1, 1.5, 10, 10)


def test_term_score_rejects_negative_idf(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_term_score(2, -1.0, 10, 10)


def test_term_score_rejects_zero_average_document_length(ranker):
    with pytest.raises(ValueError):
        ranker._calculate_term_score(2, 1.5, 10, 0)


# --------------------------------------------------
# Ranking tests
# --------------------------------------------------

def test_rank_returns_memories_in_descending_score_order(ranker):
    memories = [
        Memory(id="1", content="cooking recipes",memory_type=MemoryType.EPISODIC),
        Memory(id="2", content="machine learning algorithms", memory_type=MemoryType.EPISODIC),
        Memory(id="3", content="machine learning models and algorithms", memory_type=MemoryType.EPISODIC),
    ]

    result = ranker.rank("machine learning", memories)

    assert result[0].id == "2"
    assert result[-1].id == "1"


def test_rank_preserves_original_memory_objects(ranker, sample_memories):
    result = ranker.rank("machine learning", sample_memories)

    original_ids = {id(memory) for memory in sample_memories}
    result_ids = {id(memory) for memory in result}

    assert original_ids == result_ids


def test_rank_preserves_order_for_equal_scores(ranker):
    memories = [
        Memory(id="1", content="machine learning", memory_type=MemoryType.EPISODIC),
        Memory(id="2", content="machine learning", memory_type=MemoryType.EPISODIC),
        Memory(id="3", content="machine learning", memory_type=MemoryType.EPISODIC),
    ]

    result = ranker.rank("machine learning", memories)

    assert [memory.id for memory in result] == ["1", "2", "3"]

def test_rank_returns_empty_list_for_empty_memories(ranker):
    assert ranker.rank("machine learning", []) == []

def test_rank_handles_punctuation_only_query(ranker, sample_memories):
    result = ranker.rank("!!!", sample_memories)

    assert result == sample_memories


# --------------------------------------------------
# Rank input validation tests
# --------------------------------------------------

def test_rank_rejects_non_string_query(ranker, sample_memories):
    with pytest.raises(TypeError):
        ranker.rank(123, sample_memories)


def test_rank_rejects_empty_query(ranker, sample_memories):
    with pytest.raises(ValueError):
        ranker.rank("", sample_memories)


def test_rank_rejects_whitespace_query(ranker, sample_memories):
    with pytest.raises(ValueError):
        ranker.rank("   ", sample_memories)


def test_rank_rejects_non_list_memories(ranker):
    with pytest.raises(TypeError):
        ranker.rank("machine learning", "not a list")


def test_rank_rejects_invalid_memory_objects(ranker):
    with pytest.raises(TypeError):
        ranker.rank("machine learning", ["not a memory"])
