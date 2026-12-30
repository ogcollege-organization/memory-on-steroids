import pytest

from memory_on_steroids.evaluation.evaluator import RetrievalEvaluator
from memory_on_steroids.evaluation.models import (
    EvaluationCase,
    EvaluationDataset,
)
from memory_on_steroids.models.memory import Memory
from memory_on_steroids.retrieval.engine import RetrievalEngine
from memory_on_steroids.storage import InMemoryStore
from memory_on_steroids.types.memory_type import MemoryType


def create_memory(memory_id: str) -> Memory:
    return Memory(
        id=memory_id,
        content=f"Content for {memory_id}",
        memory_type=MemoryType.EPISODIC,
        source="test",
    )

class FakeRetrievalEngine:
    """A deterministic retrieval engine for evaluation tests."""

    def __init__(self, results):
        self.results = results
        self.received_queries = []

    def retrieve(self, query, limit=None):
        self.received_queries.append(query)
        return self.results.get(query, [])[:limit]


@pytest.fixture
def engine():
    return RetrievalEngine(store=InMemoryStore())


@pytest.fixture
def dataset():
    return EvaluationDataset(
        cases=[
            EvaluationCase(
                query="Preferred programming language?",
                relevant_memory_ids={"memory-1"},
            ),
            EvaluationCase(
                query="University attended?",
                relevant_memory_ids={"memory-2"},
            ),
        ]
    )


def test_evaluator_accepts_valid_configuration(engine, dataset):
    evaluator = RetrievalEvaluator(
        retrieval_engine=engine,
        dataset=dataset,
        k_values=[3, 5, 10],
    )

    assert evaluator.retrieval_engine is engine
    assert evaluator.dataset is dataset
    assert evaluator.k_values == (3, 5, 10)


def test_evaluator_rejects_invalid_retrieval_engine(dataset):
    with pytest.raises(TypeError, match="retrieval_engine"):
        RetrievalEvaluator(
            retrieval_engine="invalid",
            dataset=dataset,
            k_values=[5],
        )


def test_evaluator_rejects_invalid_dataset(engine):
    with pytest.raises(TypeError, match="dataset"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset="invalid",
            k_values=[5],
        )


def test_evaluator_rejects_empty_k_values(engine, dataset):
    with pytest.raises(ValueError, match="k_values cannot be empty"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset=dataset,
            k_values=[],
        )


def test_evaluator_rejects_non_positive_k(engine, dataset):
    with pytest.raises(ValueError, match="positive integers"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset=dataset,
            k_values=[3, 0, 5],
        )


def test_evaluator_rejects_boolean_k(engine, dataset):
    with pytest.raises(TypeError, match="positive integers"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset=dataset,
            k_values=[3, True],
        )


def test_evaluator_rejects_duplicate_k_values(engine, dataset):
    with pytest.raises(ValueError, match="unique"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset=dataset,
            k_values=[3, 5, 3],
        )


def test_evaluator_rejects_non_list_k_values(engine, dataset):
    with pytest.raises(TypeError, match="k_values must be a list"):
        RetrievalEvaluator(
            retrieval_engine=engine,
            dataset=dataset,
            k_values=(3, 5),
        )


def test_evaluator_runs_every_dataset_query(dataset):
    fake_engine = FakeRetrievalEngine(
        {
            "Preferred programming language?": [],
            "University attended?": [],
        }
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=fake_engine,
        dataset=dataset,
        k_values=[3, 5],
    )

    evaluator.evaluate()

    assert fake_engine.received_queries == [
        "Preferred programming language?",
        "University attended?",
    ]


def test_evaluator_returns_all_expected_metrics(dataset):
    fake_engine = FakeRetrievalEngine(
        {
            "Preferred programming language?": [],
            "University attended?": [],
        }
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=fake_engine,
        dataset=dataset,
        k_values=[3, 5],
    )

    results = evaluator.evaluate()

    assert set(results) == {
        "precision@3",
        "recall@3",
        "ndcg@3",
        "precision@5",
        "recall@5",
        "ndcg@5",
        "mrr",
    }


def test_evaluator_returns_zero_when_no_results_are_relevant(dataset):
    fake_engine = FakeRetrievalEngine(
        {
            "Preferred programming language?": [],
            "University attended?": [],
        }
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=fake_engine,
        dataset=dataset,
        k_values=[3],
    )

    results = evaluator.evaluate()

    assert results["precision@3"] == 0.0
    assert results["recall@3"] == 0.0
    assert results["ndcg@3"] == 0.0
    assert results["mrr"] == 0.0

def test_evaluator_calculates_mrr_correctly(dataset):
    memory_1 = create_memory("memory-1")
    memory_2 = create_memory("memory-2")

    fake_engine = FakeRetrievalEngine(
        {
            "Preferred programming language?": [memory_2, memory_1],
            "University attended?": [memory_1, memory_2],
        }
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=fake_engine,
        dataset=dataset,
        k_values=[1, 3],
    )

    results = evaluator.evaluate()

    assert results["mrr"] == 0.5


def test_evaluator_averages_metrics_across_queries(dataset):
    memory_1 = create_memory("memory-1")
    memory_2 = create_memory("memory-2")

    fake_engine = FakeRetrievalEngine(
        {
            "Preferred programming language?": [memory_1, memory_2],
            "University attended?": [memory_1, memory_2],
        }
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=fake_engine,
        dataset=dataset,
        k_values=[1],
    )

    results = evaluator.evaluate()

    assert results["precision@1"] == 0.5
    assert results["recall@1"] == 0.5
    assert results["mrr"] == 0.75


def test_evaluator_works_with_real_retrieval_engine():
    from memory_on_steroids.evaluation.evaluator import RetrievalEvaluator
    from memory_on_steroids.evaluation.models import (
        EvaluationCase,
        EvaluationDataset,
    )
    from memory_on_steroids.storage import InMemoryStore

    memory_1 = create_memory("memory-1")
    memory_2 = create_memory("memory-2")

    store = InMemoryStore()
    store.add(memory_1)
    store.add(memory_2)

    engine = RetrievalEngine(store=store)

    dataset = EvaluationDataset(
        cases=[
            EvaluationCase(
                query="Preferred programming language?",
                relevant_memory_ids={"memory-1"},
            )
        ]
    )

    evaluator = RetrievalEvaluator(
        retrieval_engine=engine,
        dataset=dataset,
        k_values=[1, 2],
    )

    results = evaluator.evaluate()

    assert "precision@1" in results
    assert "recall@1" in results
    assert "ndcg@1" in results
    assert "mrr" in results
