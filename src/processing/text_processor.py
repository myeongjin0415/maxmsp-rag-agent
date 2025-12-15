"""
Text Processing Module
Handles text cleaning, chunking, and preparation for embedding
"""
import re
import json
from typing import List, Dict
from dataclasses import dataclass, asdict
from pathlib import Path

import tiktoken


@dataclass
class TextChunk:
    """Represents a chunk of text ready for embedding"""
    id: str
    text: str
    metadata: Dict
    token_count: int
    
    def to_dict(self) -> dict:
        return asdict(self)


class TextProcessor:
    """Process and chunk documents for RAG pipeline"""
    
    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        model: str = "text-embedding-3-small"
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        try:
            self.tokenizer = tiktoken.encoding_for_model(model)
        except KeyError:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        return len(self.tokenizer.encode(text))
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        text = text.encode('utf-8', errors='ignore').decode('utf-8')
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        text = text.strip()
        return text
    
    def split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        abbreviations = ['Mr.', 'Mrs.', 'Dr.', 'Prof.', 'vs.', 'etc.', 'e.g.', 'i.e.']
        for abbr in abbreviations:
            text = text.replace(abbr, abbr.replace('.', '<DOT>'))
        
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.replace('<DOT>', '.') for s in sentences]
        
        return [s.strip() for s in sentences if s.strip()]
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[TextChunk]:
        """Split text into semantic chunks"""
        if not text:
            return []
        
        metadata = metadata or {}
        text = self.clean_text(text)
        sentences = self.split_into_sentences(text)
        
        if not sentences:
            return []
        
        chunks = []
        current_chunk = []
        current_tokens = 0
        chunk_idx = 0
        
        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append(self._create_chunk(chunk_text, metadata, chunk_idx))
                chunk_idx += 1
                
                # Keep overlap
                overlap_tokens = 0
                overlap_sentences = []
                for s in reversed(current_chunk):
                    s_tokens = self.count_tokens(s)
                    if overlap_tokens + s_tokens > self.chunk_overlap:
                        break
                    overlap_sentences.insert(0, s)
                    overlap_tokens += s_tokens
                
                current_chunk = overlap_sentences
                current_tokens = overlap_tokens
            
            current_chunk.append(sentence)
            current_tokens += sentence_tokens
        
        # Don't forget the last chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(self._create_chunk(chunk_text, metadata, chunk_idx))
        
        return chunks
    
    def _create_chunk(self, text: str, metadata: Dict, idx: int) -> TextChunk:
        """Create a TextChunk object"""
        source_url = metadata.get('url', 'unknown')
        chunk_id = f"{self._url_to_id(source_url)}_{idx}"
        
        return TextChunk(
            id=chunk_id,
            text=text,
            metadata={**metadata, 'chunk_index': idx},
            token_count=self.count_tokens(text)
        )
    
    def _url_to_id(self, url: str) -> str:
        """Convert URL to a valid unique ID string"""
        import hashlib
        # Use hash to ensure uniqueness
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        id_str = re.sub(r'https?://', '', url)
        id_str = re.sub(r'[^\w]', '_', id_str)
        # Combine truncated ID with hash for uniqueness
        return f"{id_str[:40]}_{url_hash}"
    
    def process_documents(self, documents: List[Dict]) -> List[TextChunk]:
        """Process a list of documents into chunks"""
        all_chunks = []
        
        for doc in documents:
            content = doc.get('content', '')
            metadata = {
                'url': doc.get('url', ''),
                'title': doc.get('title', ''),
                'category': doc.get('category', ''),
            }
            
            chunks = self.chunk_text(content, metadata)
            all_chunks.extend(chunks)
        
        return all_chunks
    
    def load_and_process(self, filepath: str) -> List[TextChunk]:
        """Load documents from JSON and process them"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle both dict format (with 'documents' key) and list format
        if isinstance(data, dict):
            documents = data.get('documents', [])
        elif isinstance(data, list):
            documents = data
        else:
            documents = []
        
        return self.process_documents(documents)
    
    def save_chunks(self, chunks: List[TextChunk], filepath: str) -> Path:
        """Save processed chunks to JSON"""
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'total_chunks': len(chunks),
            'chunks': [chunk.to_dict() for chunk in chunks]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return output_path