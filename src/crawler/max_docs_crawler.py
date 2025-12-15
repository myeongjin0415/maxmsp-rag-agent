"""
MaxMSP Documentation Crawler
Crawls the official Cycling'74 documentation for Max/MSP 9
"""
import json
import time
import logging
from pathlib import Path
from typing import List, Set, Optional
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

from .utils import clean_text, extract_code_blocks, extract_metadata, is_valid_doc_url, normalize_url

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Represents a crawled document"""
    url: str
    title: str
    content: str
    category: str
    code_blocks: List[dict]
    metadata: dict
    
    def to_dict(self) -> dict:
        return asdict(self)


class MaxDocsCrawler:
    """Crawler for MaxMSP official documentation"""
    
    # Updated URL structure (2024+)
    BASE_URL = 'https://docs.cycling74.com'
    
    # Comprehensive seed paths for complete documentation coverage
    SEED_PATHS = [
        # Main pages
        '/',
        
        # User Guide (Max 9 features, concepts)
        '/userguide/',
        '/userguide/new_in_max9/',
        '/userguide/documentation_window/',
        '/userguide/m4l/',
        '/userguide/m4l/live_api/',
        
        # Object & Operator Reference (CRITICAL - all Max objects)
        '/reference/',
        
        # API References
        '/apiref/',
        '/apiref/js/',           # JavaScript API
        '/apiref/lom/',          # Live Object Model
        '/apiref/nodeformax/',   # Node for Max
        
        # Learn - All tutorial series
        '/learn/',
        '/learn/series/max-tutorials/',
        '/learn/series/msp-tutorials/',
        '/learn/series/jitter-tutorials/',
        '/learn/series/jitter_geometry/',
        '/learn/series/javascript-custom-drawing/',
        '/learn/series/polish-your-pixels/',
        
        # Individual articles (will discover more through crawling)
        '/learn/articles/',
        
        # ======== LEGACY Max8 Gen Documentation (CRITICAL for Gen~) ========
        # Gen overview and topic
        '/legacy/max8/vignettes/gen_topic',
        '/legacy/max8/vignettes/gen_overview',
        
        # Gen operators reference (cycle, phasor, history, etc.)
        '/legacy/max8/vignettes/gen_common_operators',
        '/legacy/max8/vignettes/gen~_operators',
        '/legacy/max8/vignettes/gen_jitter_operators',
        
        # GenExpr language reference
        '/legacy/max8/vignettes/gen_genexpr',
        
        # Gen object references
        '/legacy/max8/refpages/gen~',
        '/legacy/max8/refpages/jit.gen',
        '/legacy/max8/refpages/jit.pix',
        '/legacy/max8/refpages/jit.gl.pix',
    ]
    
    def __init__(
        self,
        output_dir: str = "./data/raw",
        crawl_delay: float = 1.0,
        max_pages: int = 500,
        version: str = 'max9'
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.crawl_delay = crawl_delay
        self.max_pages = max_pages
        self.version = version
        self.base_url = self.BASE_URL
        self.base_domain = urlparse(self.base_url).netloc
        
        self.visited_urls: Set[str] = set()
        self.documents: List[Document] = []
        self.failed_urls: List[str] = []
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
    
    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a single page"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            if 'text/html' not in response.headers.get('content-type', ''):
                return None
            
            return BeautifulSoup(response.text, 'lxml')
        except requests.RequestException as e:
            logger.warning(f"Failed to fetch {url}: {e}")
            self.failed_urls.append(url)
            return None
    
    def extract_content(self, soup: BeautifulSoup, url: str) -> Optional[Document]:
        """Extract document content from a page"""
        content_selectors = ['main', 'article', '.content', '#content', 'body']
        
        main_content = None
        for selector in content_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if not main_content:
            return None
        
        for tag in main_content.select('nav, aside, footer, script, style'):
            tag.decompose()
        
        text_content = clean_text(main_content.get_text(separator=' ', strip=True))
        
        if len(text_content) < 100:
            return None
        
        metadata = extract_metadata(soup, url)
        code_blocks = extract_code_blocks(main_content)
        category = self._categorize_url(url)
        
        return Document(
            url=url,
            title=metadata['title'],
            content=text_content,
            category=category,
            code_blocks=code_blocks,
            metadata=metadata
        )
    
    def _categorize_url(self, url: str) -> str:
        """Categorize a URL based on its path"""
        path = urlparse(url).path.lower()
        
        if '/apiref/' in path:
            if '/jitter/' in path:
                return 'reference/jitter'
            elif '/msp/' in path:
                return 'reference/msp'
            elif '/max/' in path:
                return 'reference/max'
            return 'reference'
        elif '/learn/' in path or '/tutorials' in path:
            return 'tutorial'
        elif '/userguide/' in path:
            return 'guide'
        return 'general'
    
    def extract_links(self, soup: BeautifulSoup, current_url: str) -> List[str]:
        """Extract valid links from a page"""
        links = []
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = normalize_url(href, current_url)
            
            if is_valid_doc_url(absolute_url, self.base_domain):
                links.append(absolute_url)
        
        return list(set(links))
    
    def crawl(self) -> List[Document]:
        """Execute the crawl"""
        logger.info(f"Starting crawl of {self.base_url}")
        
        url_queue = [urljoin(self.base_url, path) for path in self.SEED_PATHS]
        pbar = tqdm(total=self.max_pages, desc="Crawling")
        
        while url_queue and len(self.documents) < self.max_pages:
            url = url_queue.pop(0)
            
            if url in self.visited_urls:
                continue
            
            self.visited_urls.add(url)
            
            soup = self.fetch_page(url)
            if not soup:
                continue
            
            doc = self.extract_content(soup, url)
            if doc:
                self.documents.append(doc)
                pbar.update(1)
            
            new_links = self.extract_links(soup, url)
            for link in new_links:
                if link not in self.visited_urls:
                    url_queue.append(link)
            
            time.sleep(self.crawl_delay)
        
        pbar.close()
        logger.info(f"Crawl complete. Documents: {len(self.documents)}")
        return self.documents
    
    def save(self, filename: str = None) -> Path:
        """Save crawled documents to JSON"""
        if filename is None:
            filename = f"{self.version}_docs.json"
        
        output_path = self.output_dir / filename
        
        data = {
            'version': self.version,
            'base_url': self.base_url,
            'total_documents': len(self.documents),
            'documents': [doc.to_dict() for doc in self.documents]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved {len(self.documents)} documents to {output_path}")
        return output_path