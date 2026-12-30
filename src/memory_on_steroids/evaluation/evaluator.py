from dataclasses import dataclass
from typing import Protocol

from memory_on_steroids.evaluation.metrics import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from memory_on_steroids.evaluation.models import EvaluationDataset
from memory_on_steroids.models import Memory


class RetrievalEngineProtocol(Protocol):
    """Interface required by the retrieval evaluator."""

    def retrieve(
        self,
        query: str,
        limit: int | None = None,
    ) -> list[Memory]:
        ...

@dataclass(frozen=True)
class RetrievalEvaluator:
    """Evaluate a retrieval engine against a labelled dataset."""

    retrieval_engine: RetrievalEngineProtocol
    dataset: EvaluationDataset
    k_values: list[int]

    def __post_init__(self) -> None:
        if not callable(getattr(self.retrieval_engine, "retrieve", None)):
            raise TypeError("retrieval_engine must provide a callable retrieve method")
        if not isinstance(self.dataset, EvaluationDataset):
            raise TypeError("dataset must be an EvaluationDataset instance")

        if not isinstance(self.k_values, list):
            raise TypeError("k_values must be a list")

        if not self.k_values:
            raise ValueError("k_values cannot be empty")

        for k in self.k_values:
            if isinstance(k, bool) or not isinstance(k, int):
                raise TypeError("k_values must contain positive integers")

            if k <= 0:
                raise ValueError("k_values must contain positive integers")

        if len(set(self.k_values)) != len(self.k_values):
            raise ValueError("k_values must be unique")

        object.__setattr__(self, "k_values", tuple(self.k_values))

    def evaluate(self) -> dict[str,float]:
        """Evaluate retrieval performance across the dataset."""

        metric_totals ={
            f"{metric}@{k}":0.0
            for k in self.k_values
            for metric in ("precision", "recall", "ndcg")
        }

        metric_totals["mrr"] = 0.0

        for case in self.dataset.cases:
            retrieved_memories = self.retrieval_engine.retrieve(
                query=case.query,
                limit=None
            )

            retrieved_ids = [memory.id for memory in retrieved_memories]

            for k in self.k_values:
                metric_totals[f"precision@{k}"]+= precision_at_k(
                    retrieved_ids,
                    case.relevant_memory_ids,
                    k,
                )

                metric_totals[f"recall@{k}"]+= recall_at_k(
                    retrieved_ids,
                    case.relevant_memory_ids,
                    k
                )

                metric_totals[f"ndcg@{k}"]+=ndcg_at_k(
                    retrieved_ids,
                    case.relevant_memory_ids,
                    k,
                )


            metric_totals["mrr"]+=reciprocal_rank(
                retrieved_ids,
                case.relevant_memory_ids
            )

        number_of_cases = len(self.dataset.cases)

        return {
            metric: total / number_of_cases
            for metric, total in metric_totals.items()
        }


