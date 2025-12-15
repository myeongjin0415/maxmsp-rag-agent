"""
Retriever Module
High-level retrieval interface for RAG pipeline
"""
from typing import List, Dict, Tuple
from dataclasses import dataclass

from .vector_store import VectorStore
from ..processing.embedder import Embedder


@dataclass
class RetrievalResult:
    """Represents a single retrieval result"""
    id: str
    text: str
    score: float
    metadata: Dict
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'text': self.text,
            'score': self.score,
            'metadata': self.metadata
        }


class Retriever:
    """High-level retriever for RAG pipeline"""
    
    def __init__(
        self,
        vector_store: VectorStore,
        embedder: Embedder,
        default_top_k: int = 5
    ):
        self.vector_store = vector_store
        self.embedder = embedder
        self.default_top_k = default_top_k
    
    def retrieve(
        self,
        query: str,
        top_k: int = None,
        category_filter: str = None,
        min_score: float = 0.0
    ) -> List[RetrievalResult]:
        """Retrieve relevant documents for a query"""
        top_k = top_k or self.default_top_k
        
        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)
        
        # Build metadata filter
        where_filter = None
        if category_filter:
            where_filter = {"category": category_filter}
        
        # Query vector store
        raw_results = self.vector_store.query(
            query_embedding=query_embedding,
            n_results=top_k * 2,
            where=where_filter
        )
        
        # Convert to RetrievalResult with scores
        results = []
        for doc_id, text, metadata, distance in zip(
            raw_results['ids'],
            raw_results['documents'],
            raw_results['metadatas'],
            raw_results['distances']
        ):
            score = 1 - distance  # Convert distance to similarity
            
            if score >= min_score:
                results.append(RetrievalResult(
                    id=doc_id,
                    text=text,
                    score=score,
                    metadata=metadata or {}
                ))
        
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]
    
    def retrieve_with_context(
        self,
        query: str,
        top_k: int = None,
        include_sources: bool = True
    ) -> Tuple[str, List[RetrievalResult]]:
        """Retrieve and format context for LLM"""
        results = self.retrieve(query, top_k)
        
        if not results:
            return "", []
        
        # Format context for LLM
        context_parts = []
        for i, result in enumerate(results, 1):
            part = f"[Document {i}]\n{result.text}"
            if include_sources and result.metadata.get('title'):
                part += f"\n(Source: {result.metadata['title']})"
            context_parts.append(part)
        
        context = "\n\n".join(context_parts)
        return context, results


def create_retriever(
    persist_directory: str = "./data/vectordb",
    collection_name: str = "maxmsp_docs",
    api_key: str = None,
    embedding_model: str = "text-embedding-3-small"
) -> Retriever:
    """Factory function to create a configured retriever"""
    vector_store = VectorStore(
        persist_directory=persist_directory,
        collection_name=collection_name
    )
    
    embedder = Embedder(
        api_key=api_key,
        model=embedding_model
    )
    
    return Retriever(vector_store=vector_store, embedder=embedder)