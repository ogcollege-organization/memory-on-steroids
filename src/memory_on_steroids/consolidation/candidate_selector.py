from collections.abc import Callable

from memory_on_steroids.models import Memory, MemoryQuery
from memory_on_steroids.storage import MemoryStore
from memory_on_steroids.types import MemoryType


class CandidateSelector:
    """Selects episodic memories eligible for consolidation."""

    def __init__(
        self,
        store: MemoryStore,
        consolidated_source_ids_provider: Callable[[], set[str]] | None=None,
        ) -> None:
        self.store = store
        self.consolidated_source_ids_provider = consolidated_source_ids_provider

    def select(
        self,
        query: MemoryQuery | None = None,
        exclude_consolidated:bool=False,
        ) -> list[Memory]:
        """Select episodic memories matching the supplied criteria."""

        if query is None:
            query = MemoryQuery(memory_type=MemoryType.EPISODIC)

        elif query.memory_type not in (None, MemoryType.EPISODIC):
            raise ValueError(
                "CandidateSelector only supports episodic memories."
            )

        episodic_query = MemoryQuery(
            query=query.query,
            memory_type=MemoryType.EPISODIC,
            source=query.source,
            metadata=query.metadata,
            created_after=query.created_after,
            created_before=query.created_before,
        )

        candidates = self.store.search(episodic_query)

        if exclude_consolidated:
            if self.consolidated_source_ids_provider is None:
                raise ValueError(
                    "A consolidated source IDs provider is required "
                    "when exclude_consolidated=True."
                )
            consolidated_memory_ids = self.consolidated_source_ids_provider()

            if not isinstance(consolidated_memory_ids,set):
                 raise TypeError(
                    "The consolidated source IDs provider must return a set."
                )

            if not all(
                isinstance(memory_id, str) and memory_id.strip()
                for memory_id in consolidated_memory_ids
                ):
                raise ValueError(
                    "The consolidated source IDs provider must return "
                    "a set containing non-empty strings."
                )
            candidates = [
                memory for memory in candidates
                if memory.id not in consolidated_memory_ids
            ]

        return candidates[query.offset:] if query.limit is None else candidates[
            query.offset : query.offset + query.limit
        ]