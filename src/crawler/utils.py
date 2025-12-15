"""
Utility functions for web crawling and text processing
"""
import re
from typing import List
from urllib.parse import urljoin, urlparse, urlunparse
from bs4 import BeautifulSoup


def clean_text(text: str) -> str:
    """Clean and normalize text content"""
    if not text:
        return ""
    
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def extract_code_blocks(soup: BeautifulSoup) -> List[dict]:
    """Extract code blocks from HTML"""
    code_blocks = []
    
    for pre in soup.find_all('pre'):
        code = pre.find('code')
        if code:
            language = ""
            if code.get('class'):
                for cls in code.get('class'):
                    if cls.startswith('language-'):
                        language = cls.replace('language-', '')
                        break
            
            code_blocks.append({
                'language': language or 'maxmsp',
                'code': code.get_text(strip=True)
            })
    
    return code_blocks


def extract_metadata(soup: BeautifulSoup, url: str) -> dict:
    """Extract metadata from a page"""
    metadata = {
        'url': url,
        'title': '',
        'description': '',
        'keywords': []
    }
    
    title_tag = soup.find('title')
    if title_tag:
        metadata['title'] = clean_text(title_tag.get_text())
    
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc:
        metadata['description'] = meta_desc.get('content', '')
    
    return metadata


def is_valid_doc_url(url: str, base_domain: str) -> bool:
    """Check if URL is a valid documentation URL to crawl"""
    if not url:
        return False
    
    if base_domain not in url:
        return False
    
    skip_extensions = ['.pdf', '.zip', '.dmg', '.exe', '.png', '.jpg', '.gif', '.svg', '.css', '.js']
    for ext in skip_extensions:
        if url.lower().endswith(ext):
            return False
    
    skip_paths = ['/search', '/login', '/signup', '/download']
    for path in skip_paths:
        if path in url.lower():
            return False
    
    return True


def normalize_url(url: str, base_url: str) -> str:
    """Normalize a URL to absolute form"""
    absolute_url = urljoin(base_url, url)
    
    parsed = urlparse(absolute_url)
    normalized = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        '', '', ''
    ))
    
    if normalized.endswith('/') and len(normalized) > len(parsed.scheme) + 3:
        normalized = normalized[:-1]
    
    return normalized