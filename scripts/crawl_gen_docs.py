"""
Crawl Gen~ specific documentation from legacy Max8 docs
Gen operators, GenExpr, and tutorials
"""
import json
import time
import sys
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.crawler.utils import clean_text, extract_code_blocks

# Gen-specific URLs to crawl
GEN_URLS = [
    # Gen Overview & Topics
    'https://docs.cycling74.com/legacy/max8/vignettes/gen_topic',
    'https://docs.cycling74.com/legacy/max8/vignettes/gen_overview',
    
    # CRITICAL: Operators Reference
    'https://docs.cycling74.com/legacy/max8/vignettes/gen_common_operators',
    'https://docs.cycling74.com/legacy/max8/vignettes/gen~_operators',
    'https://docs.cycling74.com/legacy/max8/vignettes/gen_jitter_operators',
    
    # GenExpr Language
    'https://docs.cycling74.com/legacy/max8/vignettes/gen_genexpr',
    
    # Object References
    'https://docs.cycling74.com/legacy/max8/refpages/gen~',
    'https://docs.cycling74.com/legacy/max8/refpages/jit.gen',
    'https://docs.cycling74.com/legacy/max8/refpages/jit.pix',
    'https://docs.cycling74.com/legacy/max8/refpages/jit.gl.pix',
    
    # New Max9 Gen reference (if exists)
    'https://docs.cycling74.com/reference/gen~',
    'https://docs.cycling74.com/reference/jit.gen',
    'https://docs.cycling74.com/reference/jit.pix',
]

# Cycling74 tutorials for Gen
GEN_TUTORIALS = [
    'https://cycling74.com/tutorials/gen~-for-beginners-part-1-a-place-to-start',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-2-similarities-and-differences-1',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-3-counting-and-a-world-without-bang-messages',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-4-working-with-buffers-%C2%ABand-data%C2%BB',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-5-the-codebox-operator',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-6-thinking-inside-the-codebox',
    'https://cycling74.com/tutorials/gen~-for-beginners-part-7-creating-reusable-tools',
    'https://cycling74.com/tutorials/gen-tutorial-1-the-garden-of-earthly-delays',
    'https://cycling74.com/tutorials/gen-tutorial-2a-the-joy-of-swiz',
    'https://cycling74.com/tutorials/gen-tutorial-2b-adventures-in-vectorland',
    'https://cycling74.com/tutorials/gen-tutorial-3-the-fine-art-of-surfacing',
    'https://cycling74.com/tutorials/gen-code-export-audiounits',
    'https://cycling74.com/tutorials/gen-code-export-vst',
    'https://cycling74.com/tutorials/gen-code-export-ios',
    'https://cycling74.com/tutorials/gen-code-export-isf',
]

def crawl_page(url, session):
    """Crawl a single page and extract content"""
    try:
        response = session.get(url, timeout=30)
        if response.status_code != 200:
            print(f"  ❌ {response.status_code}: {url}")
            return None
            
        soup = BeautifulSoup(response.text, 'lxml')
        
        # Extract title
        title = soup.find('title')
        title = title.get_text().strip() if title else url.split('/')[-1]
        
        # Try different content selectors
        content_elem = (
            soup.find('article') or 
            soup.find('main') or 
            soup.find('div', class_='content') or
            soup.find('div', class_='markdown') or
            soup.find('body')
        )
        
        if not content_elem:
            print(f"  ⚠️ No content found: {url}")
            return None
        
        content = clean_text(content_elem.get_text())
        code_blocks = extract_code_blocks(content_elem)
        
        # Determine category
        if 'operators' in url.lower():
            category = 'gen-operators'
        elif 'genexpr' in url.lower():
            category = 'genexpr'
        elif 'tutorial' in url.lower():
            category = 'gen-tutorial'
        elif 'refpages' in url or '/reference/' in url:
            category = 'gen-reference'
        else:
            category = 'gen-overview'
        
        doc = {
            'url': url,
            'title': title,
            'content': content,
            'category': category,
            'code_blocks': code_blocks,
            'metadata': {
                'source': 'cycling74-gen',
                'type': 'gen-documentation'
            }
        }
        
        print(f"  ✅ {len(content):,} chars: {title[:50]}")
        return doc
        
    except Exception as e:
        print(f"  ❌ Error: {url} - {e}")
        return None

def main():
    print("=" * 60)
    print("🎵 Gen~ Documentation Crawler")
    print("=" * 60)
    
    output_path = Path("data/raw/max9_gen_docs.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    })
    
    documents = []
    
    # Crawl documentation pages
    print("\n📚 Crawling Gen Documentation...")
    for url in GEN_URLS:
        doc = crawl_page(url, session)
        if doc:
            documents.append(doc)
        time.sleep(0.5)
    
    # Crawl tutorials
    print("\n📖 Crawling Gen Tutorials...")
    for url in GEN_TUTORIALS:
        doc = crawl_page(url, session)
        if doc:
            documents.append(doc)
        time.sleep(0.5)
    
    # Save results
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 60)
    print(f"✅ Gen~ Documentation Crawl Complete!")
    print(f"   📄 Documents collected: {len(documents)}")
    print(f"   💾 Saved to: {output_path}")
    
    # Summary by category
    categories = {}
    for doc in documents:
        cat = doc['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    print("\n📊 By Category:")
    for cat, count in sorted(categories.items()):
        print(f"   {cat}: {count}")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
