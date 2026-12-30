import pytest

from memory_on_steroids.evaluation.models import (
    EvaluationCase,
    EvaluationDataset,
)


def test_evaluation_case_accepts_valid_data():
    case = EvaluationCase(
        query="What programming language does the user prefer?",
        relevant_memory_ids={"memory-1", "memory-2"},
    )

    assert case.query == "What programming language does the user prefer?"
    assert case.relevant_memory_ids == {"memory-1", "memory-2"}


@pytest.mark.parametrize("query", ["", "   "])
def test_evaluation_case_rejects_empty_query(query):
    with pytest.raises(ValueError, match="query cannot be empty"):
        EvaluationCase(
            query=query,
            relevant_memory_ids={"memory-1"},
        )


def test_evaluation_case_rejects_non_string_query():
    with pytest.raises(TypeError, match="query must be a string"):
        EvaluationCase(
            query=123,
            relevant_memory_ids={"memory-1"},
        )


def test_evaluation_case_rejects_non_set_memory_ids():
    with pytest.raises(TypeError, match="must be a set"):
        EvaluationCase(
            query="Test query",
            relevant_memory_ids=["memory-1"],
        )


def test_evaluation_case_rejects_empty_memory_ids():
    with pytest.raises(ValueError, match="cannot be empty"):
        EvaluationCase(
            query="Test query",
            relevant_memory_ids=set(),
        )


def test_evaluation_case_rejects_non_string_memory_id():
    with pytest.raises(TypeError, match="Every memory ID must be a string"):
        EvaluationCase(
            query="Test query",
            relevant_memory_ids={"memory-1", 123},
        )


def test_evaluation_case_rejects_blank_memory_id():
    with pytest.raises(ValueError, match="Memory IDs cannot be empty"):
        EvaluationCase(
            query="Test query",
            relevant_memory_ids={"memory-1", "  "},
        )


def test_evaluation_case_is_immutable():
    case = EvaluationCase(
        query="Test query",
        relevant_memory_ids={"memory-1"},
    )

    with pytest.raises(AttributeError):
        case.query = "Changed query"

def test_evaluation_case_memory_ids_are_immutable():
    case = EvaluationCase(
        query="Test query",
        relevant_memory_ids={"memory-1", "memory-2"},
    )

    with pytest.raises(AttributeError):
        case.relevant_memory_ids.add("memory-3")


def test_evaluation_dataset_accepts_valid_cases():
    cases = [
        EvaluationCase(
            query="User's preferred programming language?",
            relevant_memory_ids={"memory-1"},
        ),
        EvaluationCase(
            query="User's university?",
            relevant_memory_ids={"memory-2"},
        ),
    ]

    dataset = EvaluationDataset(cases=cases)

    assert len(dataset.cases) == 2
    assert dataset.cases[0].query == "User's preferred programming language?"
    assert dataset.cases[1].query == "User's university?"


def test_evaluation_dataset_rejects_non_list_cases():
    with pytest.raises(TypeError, match="cases must be a list"):
        EvaluationDataset(cases="invalid")


def test_evaluation_dataset_rejects_empty_cases():
    with pytest.raises(ValueError, match="cases cannot be empty"):
        EvaluationDataset(cases=[])


def test_evaluation_dataset_rejects_invalid_case_type():
    with pytest.raises(TypeError, match="Every item must be an EvaluationCase"):
        EvaluationDataset(cases=["invalid"])


def test_evaluation_dataset_rejects_mixed_case_types():
    valid_case = EvaluationCase(
        query="Test query",
        relevant_memory_ids={"memory-1"},
    )

    with pytest.raises(TypeError, match="Every item must be an EvaluationCase"):
        EvaluationDataset(cases=[valid_case, "invalid"])


def test_evaluation_dataset_cases_are_immutable():
    cases = [
        EvaluationCase(
            query="Test query",
            relevant_memory_ids={"memory-1"},
        )
    ]

    dataset = EvaluationDataset(cases=cases)

    with pytest.raises(AttributeError):
        dataset.cases.append(
            EvaluationCase(
                query="Another query",
                relevant_memory_ids={"memory-2"},
            )
        )


def test_evaluation_dataset_is_immutable():
    dataset = EvaluationDataset(
        cases=[
            EvaluationCase(
                query="Test query",
                relevant_memory_ids={"memory-1"},
            )
        ]
    )

    with pytest.raises(AttributeError):
        dataset.cases = []
