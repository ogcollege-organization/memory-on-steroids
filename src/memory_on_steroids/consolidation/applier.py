import math

from memory_on_steroids.models.consolidation import ConsolidationResult
from memory_on_steroids.models.memory import Memory
from memory_on_steroids.models.query import MemoryQuery
from memory_on_steroids.storage.base import MemoryStore
from memory_on_steroids.types.memory_type import MemoryType


class ConsolidationApplier:

    def __init__(
            self,
            memory_store: MemoryStore,
            )->None:
        if not isinstance(memory_store,MemoryStore):
            raise TypeError(f"{memory_store} needs to be of MemoryStore type")
        self.memory_store = memory_store

    def _find_existing(self,source_memory_ids:list[str])->Memory|None:
        """find existing memory with with exact same source_memory_ids.
        1. Searches only semantic memories created by consolidation.
        2. Reads the original source IDs from each memory's nested metadata.
        3. Compares source IDs as sets, so ordering does not matter.
        4. Returns the existing memory if the source sets match.
        5. Returns None if no match exists.
        """
        query = MemoryQuery(
            memory_type=MemoryType.SEMANTIC,
            source="consolidation"
        )

        existing_memories = self.memory_store.search(query)
        required_ids = set(source_memory_ids)

        for memory in existing_memories:
            consolidation_metadata = memory.metadata.get("consolidation")

            if not isinstance(consolidation_metadata,dict):
                continue

            existing_ids = consolidation_metadata.get("source_memory_ids")

            if not isinstance(existing_ids,list):
                continue

            if not all(isinstance(existing_id,str) and existing_id.strip() for existing_id in existing_ids):
                continue

            if set(existing_ids)==required_ids:
                return memory
            
        return None



    def apply(
            self,consolidated_result:ConsolidationResult,importance:float=0.8
            )->Memory:

        if not isinstance(consolidated_result,ConsolidationResult):
            raise TypeError(f"{consolidated_result} needs to be of ConsolidationResult type")
        
        existing_memory = self._find_existing(
            consolidated_result.source_memory_ids
        )

        if existing_memory is not None:
            return existing_memory

        if not isinstance(consolidated_result, ConsolidationResult):
            raise TypeError(f"{consolidated_result} is not of ConsolidationResult type")

        if not isinstance(importance,(int,float)) or isinstance(importance,bool):
            raise TypeError(
                f"importance must be an int or float, excluding bool. "
                f"Received: {type(importance).__name__}.")

        if not math.isfinite(importance):
            raise ValueError("importance must be a finite value")

        if not 0.0<=importance<=1.0:
            raise ValueError(
                f"importance must be between 0.0 and 1.0."
                f"Received: {importance}."
            )

        memory = Memory(
            content=consolidated_result.content,
            memory_type=MemoryType.SEMANTIC,
            importance=importance,
            source="consolidation",
            metadata={
                "consolidation":{
                    "source_memory_ids":consolidated_result.source_memory_ids,
                    "confidence": consolidated_result.confidence
                }
            }
        )

        self.memory_store.add(memory)

        return memory

    def get_consolidated_source_ids(self) -> set[str]:
        """Return memory IDs of episodic memories used in previous consolidations."""

        query = MemoryQuery(
            memory_type=MemoryType.SEMANTIC,
            source="consolidation"
            )
        existing_memories= self.memory_store.search(query)
        existing_ids: set[str] = set()

        for memory in existing_memories:
            consolidation_result = memory.metadata.get("consolidation")

            if not isinstance(consolidation_result,dict):
                continue

            source_memory_ids = consolidation_result.get("source_memory_ids")

            if not isinstance(source_memory_ids,list):
                continue

            if not all(isinstance(source_memory_id,str) and source_memory_id.strip() for source_memory_id in source_memory_ids):
                continue

            for source_memory_id in source_memory_ids:
                existing_ids.add(source_memory_id)

        return existing_ids
            