from memory_on_steroids.consolidation.base import ConsolidationProvider
from memory_on_steroids.consolidation.batch import ConsolidationBatchResult
from memory_on_steroids.consolidation.candidate_selector import CandidateSelector
from memory_on_steroids.consolidation.grouping import MemoryGrouper
from memory_on_steroids.models import MemoryQuery
from memory_on_steroids.models.consolidation import ConsolidationResult


class ConsolidationEngine:
    def __init__(
            self,
            candidate_selector: CandidateSelector,
            memory_grouper: MemoryGrouper,
            consolidation_provider: ConsolidationProvider
    ) -> None:
        self.candidate_selector = candidate_selector
        self.memory_grouper = memory_grouper
        self.consolidation_provider = consolidation_provider

    def consolidate(
            self,
            query: MemoryQuery | None = None,
    ) -> ConsolidationBatchResult:
        """This method converts multiple episodic memories and turn them into more useful, structured knowledge while preserving the original memories and their provenance."""

        candidates = self.candidate_selector.select(query)

        if not candidates:
            return ConsolidationBatchResult(results=[],ungrouped_memory_ids=[])

        grouping_results = self.memory_grouper.group(candidates)

        grouped_ids:list=[
            memory_id
            for group in grouping_results.groups
            for memory_id in group
        ]
        ungrouped_ids:list=grouping_results.ungrouped_memory_ids
        candidate_ids:set= {memory.id for memory in candidates}

        all_returned_ids=grouped_ids+ungrouped_ids
        unique_returned_ids = set(all_returned_ids)

        if len(all_returned_ids)!=len(unique_returned_ids):

            duplicate_ids = {
            memory_id
            for memory_id in all_returned_ids
            if all_returned_ids.count(memory_id) > 1
            }

            raise ValueError(
            "MemoryGrouper returned duplicate memory IDs. "
            f"Duplicate IDs: {sorted(duplicate_ids)}. "
            "Ensure each candidate memory appears exactly once, "
            "either in a group or in ungrouped_memory_ids."
            )

        missing_ids = candidate_ids - unique_returned_ids
        if missing_ids:
            raise ValueError(
            "MemoryGrouper failed to account for all selected candidates. "
            f"Missing IDs: {sorted(missing_ids)}. "
            "Ensure every candidate appears in a group or in ungrouped_memory_ids."
            )

        unexpected_ids = unique_returned_ids - candidate_ids
        if unexpected_ids:
            raise ValueError(f"Unexpected IDs: {sorted(unexpected_ids)}")

        memory_map = {
            memory.id: memory
            for memory in candidates
        }

        group_memories = [
        [memory_map[memory_id] for memory_id in group]
        for group in grouping_results.groups
        ]

        results =[] 

        for group in group_memories:
            result = self.consolidation_provider.consolidate(group)

            expected_ids = {memory.id for memory in group}
            
            
            if not isinstance(result,ConsolidationResult):
                raise TypeError(  "ConsolidationProvider.consolidate() must return a "
                f"ConsolidationResult, but received {type(result).__name__}. "
                "Check your custom provider's consolidate() implementation.")
            
            actual_ids = set(result.source_memory_ids)

            if expected_ids != actual_ids:
                missing_ids = expected_ids - actual_ids
                unexpected_ids = actual_ids - expected_ids
                if missing_ids:
                    raise ValueError( "ConsolidationProvider returned incorrect source_memory_ids. "
                    f"Missing IDs: {sorted(missing_ids)}. "
                    f"Unexpected IDs: {sorted(unexpected_ids)}. "
                    "Ensure the provider returns exactly the IDs of the memories passed to consolidate()."
                )

            results.append(result)

        

        return ConsolidationBatchResult(results=results, ungrouped_memory_ids=grouping_results.ungrouped_memory_ids)