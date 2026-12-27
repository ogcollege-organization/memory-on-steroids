import math

from memory_on_steroids.models.consolidation import ConsolidationResult
from memory_on_steroids.models.memory import Memory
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

    def apply(
            self,consolidated_result:ConsolidationResult,importance:float=0.8
            )->Memory:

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
        
