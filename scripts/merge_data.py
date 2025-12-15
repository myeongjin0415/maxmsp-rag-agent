#!/usr/bin/env python3
"""
Merge multiple data sources into a single comprehensive dataset
"""
import json
from pathlib import Path
from typing import List, Dict, Set


def load_json(filepath: str) -> Dict:
    """Load JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def merge_datasets(
    output_file: str = "./data/raw/max9_complete.json",
    web_file: str = "./data/raw/max9_docs.json",
    pdf_file: str = "./data/raw/pdf_docs.json"
):
    """Merge web crawl and PDF data into single dataset"""
    
    print("=" * 60)
    print("🔀 Merging Data Sources")
    print("=" * 60)
    
    all_documents = []
    seen_content_hashes: Set[str] = set()
    
    # Load web crawl data
    web_path = Path(web_file)
    if web_path.exists():
        web_data = load_json(web_file)
        print(f"📂 Web crawl: {web_data['total_documents']} documents")
        
        for doc in web_data['documents']:
            content_hash = hash(doc['content'][:500])  # Use first 500 chars for dedup
            if content_hash not in seen_content_hashes:
                seen_content_hashes.add(content_hash)
                all_documents.append(doc)
    else:
        print(f"⚠️  Web crawl file not found: {web_file}")
    
    # Load PDF data
    pdf_path = Path(pdf_file)
    if pdf_path.exists():
        pdf_data = load_json(pdf_file)
        print(f"📂 PDF extraction: {pdf_data['total_documents']} documents")
        
        added_pdf = 0
        for doc in pdf_data['documents']:
            content_hash = hash(doc['content'][:500])
            if content_hash not in seen_content_hashes:
                seen_content_hashes.add(content_hash)
                all_documents.append(doc)
                added_pdf += 1
        
        print(f"   → Added {added_pdf} unique PDF pages")
    else:
        print(f"⚠️  PDF file not found: {pdf_file}")
    
    # Deduplicate by title similarity
    print()
    print(f"📊 Total unique documents: {len(all_documents)}")
    
    # Categorize
    categories = {}
    for doc in all_documents:
        cat = doc.get('category', 'general')
        categories[cat] = categories.get(cat, 0) + 1
    
    print()
    print("📂 Category breakdown:")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"   {cat}: {count}")
    
    # Save merged dataset
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    data = {
        'version': 'max9',
        'sources': ['web_crawl', 'pdf'],
        'total_documents': len(all_documents),
        'documents': all_documents
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print()
    print(f"✅ Saved complete dataset to {output_path}")
    
    return output_path


if __name__ == "__main__":
    merge_datasets()
