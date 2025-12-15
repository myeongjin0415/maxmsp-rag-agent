"""
Vector Store Module
Manages vector database operations using ChromaDB
"""
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings


class VectorStore:
    """Vector database wrapper using ChromaDB"""
    
    def __init__(
        self,
        persist_directory: str = "./data/vectordb",
        collection_name: str = "maxmsp_docs"
    ):
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        self.collection_name = collection_name
        
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict] = None
    ) -> None:
        """Add documents with embeddings to the store"""
        if not ids:
            return
        
        # Clean metadata (ChromaDB requires simple types)
        if metadatas:
            cleaned_metadatas = []
            for meta in metadatas:
                cleaned = {}
                for k, v in meta.items():
                    if isinstance(v, (str, int, float, bool)):
                        cleaned[k] = v
                    elif isinstance(v, list):
                        cleaned[k] = json.dumps(v)
                    elif v is None:
                        cleaned[k] = ""
                    else:
                        cleaned[k] = str(v)
                cleaned_metadatas.append(cleaned)
            metadatas = cleaned_metadatas
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
    
    def add_embedded_chunks(self, embedded_chunks: List[Any], batch_size: int = 5000) -> None:
        """Add EmbeddedChunk objects to the store in batches"""
        if not embedded_chunks:
            return
        
        total = len(embedded_chunks)
        added = 0
        
        for i in range(0, total, batch_size):
            batch = embedded_chunks[i:i + batch_size]
            self.add_documents(
                ids=[chunk.id for chunk in batch],
                embeddings=[chunk.embedding for chunk in batch],
                documents=[chunk.text for chunk in batch],
                metadatas=[chunk.metadata for chunk in batch]
            )
            added += len(batch)
            print(f"   Progress: {added}/{total} documents added")
        
        print(f"✅ Total: {total} documents added to '{self.collection_name}'")
    
    def query(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Dict = None,
        where_document: Dict = None
    ) -> Dict:
        """Query the vector store"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances"]
        )
        
        return {
            'ids': results['ids'][0] if results['ids'] else [],
            'documents': results['documents'][0] if results['documents'] else [],
            'metadatas': results['metadatas'][0] if results['metadatas'] else [],
            'distances': results['distances'][0] if results['distances'] else []
        }
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a specific document by ID"""
        result = self.collection.get(
            ids=[doc_id],
            include=["documents", "metadatas"]
        )
        
        if result['ids']:
            return {
                'id': result['ids'][0],
                'document': result['documents'][0] if result['documents'] else None,
                'metadata': result['metadatas'][0] if result['metadatas'] else None
            }
        return None
    
    def delete_documents(self, ids: List[str]) -> None:
        """Delete documents by ID"""
        self.collection.delete(ids=ids)
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection"""
        return {
            'collection_name': self.collection_name,
            'document_count': self.collection.count(),
            'persist_directory': str(self.persist_directory)
        }
    
    def delete_collection(self) -> None:
        """Delete the current collection"""
        self.client.delete_collection(self.collection_name)
        print(f"Deleted collection '{self.collection_name}'")
        
        # Recreate empty collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )