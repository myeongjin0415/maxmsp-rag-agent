"""
Embedding Module
Generates embeddings using OpenAI's API
"""
import os
import json
from typing import List, Dict
from pathlib import Path
from dataclasses import dataclass

from openai import OpenAI
from tqdm import tqdm

from .text_processor import TextChunk


@dataclass
class EmbeddedChunk:
    """A text chunk with its embedding vector"""
    id: str
    text: str
    embedding: List[float]
    metadata: Dict
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'text': self.text,
            'embedding': self.embedding,
            'metadata': self.metadata
        }


class Embedder:
    """Generate embeddings for text chunks using OpenAI API"""
    
    def __init__(
        self,
        api_key: str = None,
        model: str = "text-embedding-3-small",
        batch_size: int = 100
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.batch_size = batch_size
        
        self.dimensions = {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536,
        }
    
    @property
    def embedding_dimension(self) -> int:
        return self.dimensions.get(self.model, 1536)
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return response.data[0].embedding
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = []
        
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            response = self.client.embeddings.create(
                model=self.model,
                input=batch
            )
            batch_embeddings = sorted(response.data, key=lambda x: x.index)
            embeddings.extend([e.embedding for e in batch_embeddings])
        
        return embeddings
    
    def embed_chunks(self, chunks: List[TextChunk], show_progress: bool = True) -> List[EmbeddedChunk]:
        """Generate embeddings for a list of text chunks"""
        import time
        
        if not chunks:
            return []
        
        texts = [chunk.text for chunk in chunks]
        embedded_chunks = []
        
        iterator = range(0, len(texts), self.batch_size)
        if show_progress:
            iterator = tqdm(iterator, desc="Generating embeddings")
        
        for i in iterator:
            batch_texts = texts[i:i + self.batch_size]
            batch_chunks = chunks[i:i + self.batch_size]
            
            # Retry logic for network issues
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    response = self.client.embeddings.create(
                        model=self.model,
                        input=batch_texts,
                        timeout=60.0  # 60 second timeout
                    )
                    break
                except Exception as e:
                    if attempt < max_retries - 1:
                        print(f"\n⚠️ Retry {attempt + 1}/{max_retries}: {str(e)[:50]}...")
                        time.sleep(2 ** attempt)  # Exponential backoff
                    else:
                        raise
            
            batch_embeddings = sorted(response.data, key=lambda x: x.index)
            
            for chunk, emb_data in zip(batch_chunks, batch_embeddings):
                embedded_chunks.append(EmbeddedChunk(
                    id=chunk.id,
                    text=chunk.text,
                    embedding=emb_data.embedding,
                    metadata=chunk.metadata
                ))
        
        return embedded_chunks
    
    def save_embeddings(self, embedded_chunks: List[EmbeddedChunk], filepath: str) -> Path:
        """Save embedded chunks to JSON file"""
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'model': self.model,
            'dimension': self.embedding_dimension,
            'total_chunks': len(embedded_chunks),
            'chunks': [chunk.to_dict() for chunk in embedded_chunks]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
        
        print(f"Saved {len(embedded_chunks)} embeddings to {output_path}")
        return output_path
    
    def load_embeddings(self, filepath: str) -> List[EmbeddedChunk]:
        """Load embedded chunks from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return [
            EmbeddedChunk(
                id=c['id'],
                text=c['text'],
                embedding=c['embedding'],
                metadata=c['metadata']
            )
            for c in data['chunks']
        ]