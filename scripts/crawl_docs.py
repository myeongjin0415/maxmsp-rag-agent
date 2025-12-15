#!/usr/bin/env python3
"""
Script to crawl MaxMSP documentation

Usage:
    python scripts/crawl_docs.py --version max9 --max-pages 200
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.crawler import MaxDocsCrawler


def main():
    parser = argparse.ArgumentParser(description='Crawl MaxMSP documentation')
    parser.add_argument('--version', choices=['max9', 'max8'], default='max9')
    parser.add_argument('--max-pages', type=int, default=200)
    parser.add_argument('--delay', type=float, default=1.0)
    parser.add_argument('--output-dir', type=str, default='./data/raw')
    
    args = parser.parse_args()
    
    print(f"\n{'='*50}")
    print(f"Crawling {args.version.upper()} Documentation")
    print(f"{'='*50}\n")
    
    crawler = MaxDocsCrawler(
        output_dir=args.output_dir,
        crawl_delay=args.delay,
        max_pages=args.max_pages,
        version=args.version
    )
    
    crawler.crawl()
    output_path = crawler.save()
    
    print(f"\n✓ Saved to: {output_path}")


if __name__ == "__main__":
    main()