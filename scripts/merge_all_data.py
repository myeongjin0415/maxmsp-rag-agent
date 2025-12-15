"""
Merge all data sources into a single complete dataset:
1. Web crawl data (500 page backup)
2. Gen~ specific documentation
3. PDF extracted data
"""
import json
from pathlib import Path
from collections import defaultdict

def main():
    print("=" * 60)
    print("🔄 Merging All Max 9 Documentation")
    print("=" * 60)
    
    data_dir = Path("data/raw")
    output_path = data_dir / "max9_complete.json"
    
    all_documents = []
    seen_urls = set()
    stats = defaultdict(lambda: {'count': 0, 'chars': 0})
    
    # 1. Load web crawl data (prefer new 2000-page crawl, fallback to 500-page backup)
    web_path = data_dir / "max9_docs.json"
    if not web_path.exists():
        web_path = data_dir / "max9_docs_backup.json"
    
    if web_path.exists():
        print(f"\n📚 Loading web crawl data from {web_path.name}...")
        with open(web_path, 'r', encoding='utf-8') as f:
            web_data = json.load(f)
        
        # Handle dict structure with 'documents' key
        if isinstance(web_data, dict) and 'documents' in web_data:
            web_docs = web_data['documents']
        else:
            web_docs = web_data if isinstance(web_data, list) else []
        
        for doc in web_docs:
            if isinstance(doc, dict):
                url = doc.get('url', '')
                if url not in seen_urls:
                    seen_urls.add(url)
                    all_documents.append(doc)
                    stats['web']['count'] += 1
                    stats['web']['chars'] += len(doc.get('content', ''))
        
        print(f"   ✅ Added {stats['web']['count']} web documents ({stats['web']['chars']:,} chars)")
    
    # 2. Load Gen~ specific documentation
    gen_path = data_dir / "max9_gen_docs.json"
    if gen_path.exists():
        print(f"\n🎵 Loading Gen~ documentation...")
        with open(gen_path, 'r', encoding='utf-8') as f:
            gen_docs = json.load(f)
        
        for doc in gen_docs:
            url = doc.get('url', '')
            if url not in seen_urls:
                seen_urls.add(url)
                all_documents.append(doc)
                stats['gen']['count'] += 1
                stats['gen']['chars'] += len(doc.get('content', ''))
        
        print(f"   ✅ Added {stats['gen']['count']} Gen~ documents ({stats['gen']['chars']:,} chars)")
    
    # 3. Load PDF extracted data
    pdf_path = data_dir / "pdf_docs.json"
    if pdf_path.exists():
        print(f"\n📄 Loading PDF data...")
        with open(pdf_path, 'r', encoding='utf-8') as f:
            pdf_data = json.load(f)
        
        # Handle dict structure with 'documents' key
        if isinstance(pdf_data, dict) and 'documents' in pdf_data:
            pdf_docs = pdf_data['documents']
        else:
            pdf_docs = pdf_data if isinstance(pdf_data, list) else []
        
        for doc in pdf_docs:
            if isinstance(doc, dict):
                # Generate a unique ID for PDFs
                pdf_id = f"pdf:{doc.get('title', '')}:{doc.get('metadata', {}).get('page', 0)}"
                if pdf_id not in seen_urls:
                    seen_urls.add(pdf_id)
                    all_documents.append(doc)
                    stats['pdf']['count'] += 1
                    stats['pdf']['chars'] += len(doc.get('content', ''))
        
        print(f"   ✅ Added {stats['pdf']['count']} PDF documents ({stats['pdf']['chars']:,} chars)")
    
    # Save merged data
    print(f"\n💾 Saving merged data...")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_documents, f, ensure_ascii=False, indent=2)
    
    # Calculate totals
    total_docs = len(all_documents)
    total_chars = sum(len(doc.get('content', '')) for doc in all_documents)
    
    # Category breakdown
    categories = defaultdict(int)
    for doc in all_documents:
        cat = doc.get('category', 'unknown')
        categories[cat] += 1
    
    print("\n" + "=" * 60)
    print("📊 FINAL DATASET SUMMARY")
    print("=" * 60)
    print(f"\n📁 Total Documents: {total_docs:,}")
    print(f"📝 Total Characters: {total_chars:,}")
    print(f"📦 Output File: {output_path}")
    print(f"📏 File Size: {output_path.stat().st_size / (1024*1024):.2f} MB")
    
    print("\n📈 By Source:")
    for source, s in stats.items():
        pct = (s['count'] / total_docs * 100) if total_docs > 0 else 0
        print(f"   {source}: {s['count']} docs ({pct:.1f}%), {s['chars']:,} chars")
    
    print("\n📂 By Category:")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"   {cat}: {count}")
    
    print("\n" + "=" * 60)
    print("✅ Data merge complete!")
    print("=" * 60)

if __name__ == '__main__':
    main()
