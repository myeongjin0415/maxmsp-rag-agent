#!/usr/bin/env python3
"""
Download official Max 9 PDF documentation
These PDFs contain comprehensive reference that may be missed by web crawling
"""
import os
import requests
from pathlib import Path
from tqdm import tqdm

# Official PDF documentation URLs
PDF_DOCS = {
    'Max9-UserGuide': 'https://docs.cycling74.com/api/pdfs/Max9-UserGuide/?locale=en',
    'Max9-JS-API': 'https://docs.cycling74.com/api/pdfs/Max9-JS-API/?locale=en',
    'Max9-NodeForMax-API': 'https://docs.cycling74.com/api/pdfs/Max9-NodeForMax-API/?locale=en',
    'Max9-LOM': 'https://docs.cycling74.com/api/pdfs/Max9-LOM/?locale=en',
}

def download_pdfs(output_dir: str = "./data/raw/pdfs"):
    """Download all official PDF documentation"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("📥 Downloading Max 9 Official PDF Documentation")
    print("=" * 60)
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    downloaded = []
    
    for name, url in tqdm(PDF_DOCS.items(), desc="Downloading PDFs"):
        try:
            response = session.get(url, stream=True, timeout=120)
            response.raise_for_status()
            
            # Get filename from content-disposition or use name
            filename = f"{name}.pdf"
            filepath = output_path / filename
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            size_mb = filepath.stat().st_size / (1024 * 1024)
            print(f"   ✓ {name}: {size_mb:.1f} MB")
            downloaded.append(filepath)
            
        except Exception as e:
            print(f"   ✗ Failed to download {name}: {e}")
    
    print()
    print(f"✅ Downloaded {len(downloaded)} PDF files to {output_path}")
    return downloaded


if __name__ == "__main__":
    download_pdfs()
