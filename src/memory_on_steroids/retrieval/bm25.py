import math
import re
from collections import Counter

from memory_on_steroids.models.memory import Memory
from memory_on_steroids.retrieval.base import MemoryRanker


class BM25Ranker(MemoryRanker):

    def __init__(self,k1:float=1.5,b:float=0.75):
        
        if not isinstance(k1,(float,int)):
            raise TypeError(f"k1 should be an integer or float, current k1 value: {k1}")
        if isinstance(k1,bool):
            raise TypeError("k1 cannot be a boolean value")
        if not math.isfinite(k1):
            raise ValueError("k1 needs to be a finite value")
        if k1<=0:
            raise ValueError(f"k1 should always be positive, current k1 value: {k1}")

        if not isinstance(b,(float,int)):
            raise TypeError(f"b should be an integer or float, current b value: {b}")
        if isinstance(b, bool):
            raise TypeError("b cannot be a boolean value")
        if not math.isfinite(b):
            raise ValueError("b needs to be a finite value")
        if not 0<=b<=1:
            raise ValueError(f"b has to between 0 and 1, current b value: {b}")

        self.k1 = k1
        self.b = b


    def _tokenize(self,text:str) -> list[str]:
        
        if not isinstance(text,str):
            raise TypeError("In order to tokenize, text needs to be string")
        
        tokens = re.findall(r'\w+',text.lower())
        return tokens

    def _calculate_term_frequency(self,tokens:list[str]) -> Counter[str]:

        if not isinstance(tokens,list):
            raise TypeError("tokens needs to be list")
        
        if not all(isinstance(token,str) for token in tokens):
            raise TypeError("token needs to be a string")

        term_frequency = Counter(tokens)

        return term_frequency

    def _calculate_document_frequency(self,documents:list[list[str]])->Counter[str]:

        if not all(isinstance(document,list) for document in documents):
            raise TypeError("Each document should be list")

        if not all(
            isinstance(memory,str)
            for document in documents
            for memory in document
            ):
            raise TypeError("Every token must be a string")

        document_frequency = Counter()

        for document in documents:
            document_frequency.update(set(document))

        return document_frequency

    def _calculate_inverse_document_frequency(
                self,
                document_frequency: Counter[str],
                total_documents: int
        ) -> dict[str,float]:

        if not isinstance(total_documents,int):
            raise TypeError("total_documents needs to be a positive integer")
        if isinstance(total_documents,bool):
            raise TypeError("total_documents cannot be boolean")
        if total_documents <=0:
            raise ValueError("total documents should be positive")

        if not isinstance(document_frequency,Counter):
            raise TypeError("document_frequency needs to be of Counter type")

        idf_scores = {}

        for term, frequency in document_frequency.items():

            if not isinstance(frequency,int):
                raise TypeError("frequency needs to be a integer type")
            
            if isinstance(frequency,bool):
                raise TypeError("frequency cannot be a boolean value")
            
            if frequency>total_documents:
                raise ValueError("term_frequency can't be more than total_documents count")

            if frequency<=0:
                raise ValueError("Frequency must be positive")

            numerator = total_documents - frequency + 0.5
            denominator = frequency + 0.5
            idf_scores[term] = math.log(1+(numerator/denominator))

        return idf_scores

    def _calculate_average_document_length(
            self, documents: list[list[str]]
    ) -> float:

        if not all(isinstance(document,list) for document in documents):
            raise TypeError("document should be a list")

        if not all(
            isinstance(memory,str)
            for document in documents
            for memory in document
            ):
            raise TypeError("memory should be a string")

        if not len(documents):
            raise ValueError("length of documents cannot be zero")

        number_of_tokens_per_document = [len(document) for document in documents]

        return float(sum(number_of_tokens_per_document)/len(number_of_tokens_per_document))


    def _calculate_term_score(
            self,
            term_frequency: int,
            inverse_document_frequency: float,
            document_length: int,
            average_document_length: float
    ) -> float:

        if not isinstance(term_frequency,int):
            raise TypeError("term_frequency should be an integer")
        if isinstance(term_frequency,bool):
            raise TypeError("term_frequency cannot be a boolean value")
        if term_frequency<0:
            raise ValueError("term_frequency should be positive")

        if not isinstance(inverse_document_frequency,(float,int)):
            raise TypeError("inverse_document_frequency should be float")
        if inverse_document_frequency<0:
            raise ValueError("inverse_document_frequency should be positive")
        if not math.isfinite(inverse_document_frequency):
            raise ValueError("inverse_document_frequency must be finite")
        if isinstance(inverse_document_frequency,bool):
            raise TypeError("inverse_document_frequency cannot be a boolean value")

        if not isinstance(document_length,int):
            raise TypeError("document_length should be an integer")
        if isinstance(document_length,bool):
            raise TypeError("document_length cannot be a boolean value")
        if document_length<0:
            raise ValueError("document_length should be positive")

        if not isinstance(average_document_length,(float,int)):
            raise TypeError("average_document_length should be float")
        if average_document_length<=0:
            raise ValueError("average_document_length should be positive")
        if not math.isfinite(average_document_length):
            raise ValueError("average_document_length must be finite")
        if isinstance(average_document_length,bool):
            raise TypeError("average_document_length cannot be a boolean value")

        numerator = term_frequency*(self.k1+1)
        denominator = term_frequency + self.k1*(1-self.b + self.b*(document_length/average_document_length))

        score = inverse_document_frequency*numerator/denominator

        return score
        

    def rank(self, query: str, memories: list[Memory]) -> list[Memory]:
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        if not query.strip():
            raise ValueError("query cannot be empty")
        if not isinstance(memories,list):
            raise TypeError("memories must be a list")
        if not all(isinstance(memory, Memory) for memory in memories):
            raise TypeError("memory must be Memory type.")
        if not len(memories):
            return []

        query_tokens = self._tokenize(query)
        memories_tokens = [self._tokenize(memory.content) for memory in memories]

        query_term_frequency = self._calculate_term_frequency(query_tokens)
        memory_term_frequency = [self._calculate_term_frequency(memory_tokens) for memory_tokens in memories_tokens]

        document_frequency = self._calculate_document_frequency(memories_tokens)

        idf = self._calculate_inverse_document_frequency(document_frequency,len(memories))
        average_document_length = self._calculate_average_document_length(memories_tokens)

        if average_document_length == 0:
            return memories

        memory_scores = []

        for index, term_frequency in enumerate(memory_term_frequency):
            document_length = len(memories_tokens[index])
            score = 0.0

            for term in query_term_frequency:
                term_count = term_frequency.get(term,0)
                idf_score = idf.get(term,0.0)

                term_score = self._calculate_term_score(
                    term_frequency=term_count,
                    inverse_document_frequency=idf_score,
                    document_length=document_length,
                    average_document_length=average_document_length
                )

                score+=term_score

            memory_scores.append(score)

        scores = sorted(
            zip(memories,memory_scores),
            key=lambda item: item[1],
            reverse = True
            )

        return [memory for memory, _ in scores]