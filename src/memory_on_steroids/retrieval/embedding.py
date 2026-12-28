from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Abstract interface for generating text embedding."""

    @abstractmethod
    def embed(self, content:str) -> list[float]:
        """Generate an embedding for a single text."""
        raise NotImplementedError("Yet to be implemented")

    @abstractmethod
    def embed_many(self, contents: list[str])->list[list[float]]:
        """Generate embeddings for multiple texts, preserving input order."""

        raise NotImplementedError("Yet to be implemented")
