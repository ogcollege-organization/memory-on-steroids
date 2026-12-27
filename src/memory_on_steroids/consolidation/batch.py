from dataclasses import dataclass

from memory_on_steroids.models.consolidation import ConsolidationResult


@dataclass
class ConsolidationBatchResult:
    """Represents the output of a complete consolidation run."""

    results: list[ConsolidationResult]
    ungrouped_memory_ids: list[str]

    def __post_init__(self)->None:

        if not isinstance(self.results, list):
            raise TypeError("results must be a list")
        
        if not all(
            isinstance(result,ConsolidationResult)
            for result in self.results
            ):
            raise TypeError("every value in results must be a ConsolidationResult")
        
        if not isinstance(self.ungrouped_memory_ids, list):
                    raise TypeError("ungrouped_memory_ids must be a list")

        for memory_id in self.ungrouped_memory_ids:
            if not isinstance(memory_id,str):
                raise TypeError(
                          "ungrouped memory IDs must be strings"
                    )

            if not memory_id.strip():
                raise  ValueError(
                     "ungrouped memory IDs cannot be empty"
                )


        all_ids: list[str] = []

        for result in self.results:
            all_ids.extend(result.source_memory_ids)

        all_ids.extend(self.ungrouped_memory_ids)

        if len(all_ids) != len(set(all_ids)):
             raise ValueError(
                  "memory IDs cannot appear more than once in a batch"
             )
              

       
        
