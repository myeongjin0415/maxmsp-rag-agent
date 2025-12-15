#!/usr/bin/env python3
"""
Extract text from PDF files for RAG indexing
"""
import json
import re
from pathlib import Path
from typing import List, Dict

try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False
    print("⚠️  PyMuPDF not installed. Run: pip install pymupdf")


def extract_pdf_text(pdf_path: Path) -> List[Dict]:
    """Extract text from a PDF file, page by page"""
    if not HAS_PYMUPDF:
        return []
    
    documents = []
    doc = fitz.open(pdf_path)
    
    pdf_name = pdf_path.stem
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        if len(text) > 100:  # Skip nearly empty pages
            documents.append({
                'url': f'pdf://{pdf_name}/page/{page_num + 1}',
                'title': f'{pdf_name} - Page {page_num + 1}',
                'content': text,
                'category': categorize_pdf(pdf_name),
                'code_blocks': [],
                'metadata': {
                    'source': 'pdf',
                    'pdf_name': pdf_name,
                    'page_number': page_num + 1,
                    'total_pages': len(doc)
                }
            })
    
    doc.close()
    return documents


def categorize_pdf(pdf_name: str) -> str:
    """Categorize PDF by its name"""
    name_lower = pdf_name.lower()
    if 'userguide' in name_lower:
        return 'guide'
    elif 'js-api' in name_lower or 'javascript' in name_lower:
        return 'reference/js'
    elif 'nodeformax' in name_lower:
        return 'reference/node'
    elif 'lom' in name_lower:
        return 'reference/lom'
    return 'reference'


def process_all_pdfs(pdf_dir: str = "./data/raw/pdfs", output_file: str = "./data/raw/pdf_docs.json"):
    """Process all PDFs in directory and save to JSON"""
    if not HAS_PYMUPDF:
        print("❌ PyMuPDF required. Install with: pip install pymupdf")
        return
    
    pdf_path = Path(pdf_dir)
    if not pdf_path.exists():
        print(f"❌ PDF directory not found: {pdf_path}")
        return
    
    pdf_files = list(pdf_path.glob("*.pdf"))
    
    if not pdf_files:
        print(f"❌ No PDF files found in {pdf_path}")
        return
    
    print("=" * 60)
    print("📄 Extracting text from PDF files")
    print("=" * 60)
    
    all_documents = []
    
    for pdf_file in pdf_files:
        print(f"   Processing {pdf_file.name}...")
        docs = extract_pdf_text(pdf_file)
        all_documents.extend(docs)
        print(f"   → Extracted {len(docs)} pages")
    
    # Save to JSON
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    data = {
        'version': 'max9',
        'source': 'pdf',
        'total_documents': len(all_documents),
        'documents': all_documents
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print()
    print(f"✅ Saved {len(all_documents)} documents to {output_path}")
    return output_path


if __name__ == "__main__":
    process_all_pdfs()
