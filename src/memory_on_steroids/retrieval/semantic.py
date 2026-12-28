import math

import numpy

from memory_on_steroids.models.memory import Memory
from memory_on_steroids.retrieval.base import MemoryRanker
from memory_on_steroids.retrieval.embedding import EmbeddingProvider


class SemanticRanker(MemoryRanker):

    def __init__(self, embedding_provider: EmbeddingProvider):
        
        if not isinstance(embedding_provider, EmbeddingProvider):
            raise TypeError("embedding_provider must be an EmbeddingProvider instance")

        self.embedding_provider = embedding_provider


    def _cosine_similarity(self,query_embedding:list[float],memory_embedding:list[float]) -> float:
         
        if len(query_embedding) != len(memory_embedding):
            raise ValueError("Embedding dimensions must match")

        if not all(math.isfinite(value) for value in query_embedding):
            raise ValueError("Query Embedding can't have NaN")

        if not all(math.isfinite(value) for value in memory_embedding):
            raise ValueError("Memory Embedding can't have NaN")

        if not query_embedding:
            raise ValueError("Query Embedding can't be empty")

        if not memory_embedding:
            raise ValueError("Memory Embedding can't be empty")
        
        
        query_norm = numpy.linalg.norm(query_embedding)
        memory_norm = numpy.linalg.norm(memory_embedding)

        if query_norm==0 or memory_norm==0:
            return 0.0

        return float(numpy.dot(query_embedding,memory_embedding)/(query_norm*memory_norm))
        
        
        
    def rank(self, query:str, memories:list[Memory]) -> list[Memory]:
        
        if not (isinstance(query,str) and query.strip()):
            raise ValueError("query has to be non empty string")

        if not isinstance(memories,list):
            raise TypeError("memories needs to be a list")

        if not all(isinstance(memory,Memory) for memory in memories):
            raise TypeError("memory has to be Memory type")

        if not memories:
            return []

        embedding_of_query:list[float] = self.embedding_provider.embed(query)

        memories_content = [memory.content for memory in memories]

        embedding_of_memories: list[list[float]] = self.embedding_provider.embed_many(memories_content)

        if len(embedding_of_memories) != len(memories):
            raise ValueError(
                "The number of generated embeddings must match the number of memories."
            )
        

        similarity_scores = [self._cosine_similarity(embedding_of_query, embedding_of_memory)
        for embedding_of_memory in embedding_of_memories
        ]

        memory_scores = list(zip(memories,similarity_scores))
        memory_scores.sort(key=lambda item: item[1], reverse=True)

        return [memory for memory,score in memory_scores]