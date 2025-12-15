#!/usr/bin/env python3
"""
Script to build vector index from crawled documents

Usage:
    python scripts/build_index.py
    python scripts/build_index.py --input data/raw/max9_docs.json
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from src.processing import TextProcessor, Embedder
from src.retrieval import VectorStore


def main():
    parser = argparse.ArgumentParser(description='Build vector index')
    parser.add_argument('--input', type=str, default='./data/raw/max9_docs.json')
    parser.add_argument('--output-dir', type=str, default='./data/vectordb')
    parser.add_argument('--collection', type=str, default='maxmsp_docs')
    parser.add_argument('--chunk-size', type=int, default=500)
    parser.add_argument('--overlap', type=int, default=50)
    parser.add_argument('--reset', action='store_true')
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"❌ Input file not found: {input_path}")
        print("Run crawler first: python scripts/crawl_docs.py")
        sys.exit(1)
    
    print(f"\n{'='*50}")
    print("Building Vector Index")
    print(f"{'='*50}")
    print(f"Input: {args.input}")
    print(f"Chunk size: {args.chunk_size} tokens\n")
    
    # Step 1: Process documents
    print("📄 Processing documents...")
    processor = TextProcessor(
        chunk_size=args.chunk_size,
        chunk_overlap=args.overlap
    )
    chunks = processor.load_and_process(args.input)
    print(f"   Created {len(chunks)} chunks")
    
    # Step 2: Generate embeddings
    print("\n🧠 Generating embeddings...")
    try:
        embedder = Embedder()
        embedded_chunks = embedder.embed_chunks(chunks)
        print(f"   Generated {len(embedded_chunks)} embeddings")
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    
    # Step 3: Build vector index
    print("\n🗄️ Building vector index...")
    store = VectorStore(
        persist_directory=args.output_dir,
        collection_name=args.collection
    )
    
    if args.reset:
        store.delete_collection()
    
    store.add_embedded_chunks(embedded_chunks)
    
    stats = store.get_collection_stats()
    print(f"\n{'='*50}")
    print("✅ Index built successfully!")
    print(f"Documents: {stats['document_count']}")
    print(f"Location: {stats['persist_directory']}")


if __name__ == "__main__":
    main()