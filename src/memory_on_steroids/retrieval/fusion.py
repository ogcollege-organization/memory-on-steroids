import math

from memory_on_steroids.models import Memory


class RankFusion:
    """Combine multiple ranked memory lists using Reciprocal Rank Fusion."""

    def __init__(self, k:int=60) -> None:
        if not isinstance(k,int):
            raise TypeError("k must be an integer")

        if isinstance(k, bool):
            raise TypeError("k cannot be a boolean")

        if k < 0:
            raise ValueError("k must be non-negative")

        self.k = k

    def combine(
            self,
            rankings: list[list[Memory]],
            weights: list[float] | None = None
    ) -> list[Memory]:
        """Combine multiple rankings using weighted Reciprocal Rank Fusion."""

        if not isinstance(rankings,list):
            raise TypeError("rankings must be a list")

        if not all(isinstance(ranking,list) for ranking in rankings):
            raise TypeError("Each ranking must be a list")

        if not all(
            isinstance(memory,Memory)
            for ranking in rankings
            for memory in ranking
        ):
            raise TypeError(
                "Every item in ranking must be a Memory instance"
            )

        if weights is None:
            weights = [1.0]*len(rankings)

        if not isinstance(weights, list):
            raise TypeError("weights must be a list")

        if len(weights) != len(rankings):
            raise ValueError("Number of weights must match number of rankings")

        for weight in weights:
            if not isinstance(weight,(int,float)):
                raise TypeError("Each weight must be an integer or float")

            if isinstance(weight, bool):
                raise TypeError("Weights cannot be boolean values")

            if not math.isfinite(weight):
                raise ValueError("Weights must be finite")

            if weight < 0:
                raise ValueError("Weights must be non-negative")

        scores: dict[str,float] = {}
        memories: dict[str,Memory] = {}

        for ranking,weight in zip(rankings,weights):
            memory_ids = [memory.id for memory in ranking]

            if len(memory_ids) != len(set(memory_ids)):
                raise ValueError("Duplicate memories found in ranking")

            for rank, memory in enumerate(ranking,start=1):
                memory_id = memory.id
                memories[memory_id] = memory

                scores[memory_id] = (
                    scores.get(memory_id, 0.0) + weight / (self.k + rank)
                )

        ranked_ids = sorted(
            scores,
            key = lambda memory_id: scores[memory_id],
            reverse = True,
        )

        return [memories[memory_id] for memory_id in ranked_ids] 

        