from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCase:
    """A query and its expected relevant memory IDs."""

    query: str
    relevant_memory_ids: frozenset[str]

    def __post_init__(self) -> None:
        if not isinstance(self.query, str):
            raise TypeError("query must be a string")

        if not self.query.strip():
            raise ValueError("query cannot be empty")

        if not isinstance(self.relevant_memory_ids, set):
            raise TypeError("relevant_memory_ids must be a set")

        if not self.relevant_memory_ids:
            raise ValueError("relevant_memory_ids cannot be empty")

        for memory_id in self.relevant_memory_ids:
            if not isinstance(memory_id, str):
                raise TypeError("Every memory ID must be a string")

            if not memory_id.strip():
                raise ValueError("Memory IDs cannot be empty")

        object.__setattr__(
            self,
            "relevant_memory_ids",
            frozenset(self.relevant_memory_ids)
        )

@dataclass(frozen=True)
class EvaluationDataset:
    """A collection of evaluation cases."""

    cases: list[EvaluationCase]

    def __post_init__(self) -> None:
        if not isinstance(self.cases, list):
            raise TypeError("cases must be a list")

        if not self.cases:
            raise ValueError("cases cannot be empty")

        for case in self.cases:
            if not isinstance(case, EvaluationCase):
                raise TypeError("Every item must be an EvaluationCase")

        object.__setattr__(self, "cases", tuple(self.cases))