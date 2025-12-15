"""
Complete data pipeline after crawling:
1. Merge all data sources (web, gen, pdf)
2. Build vector index
3. Run the app
"""
import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """Run a command and show output"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, shell=True, cwd=Path(__file__).parent.parent)
    if result.returncode != 0:
        print(f"❌ Failed: {description}")
        return False
    return True

def main():
    print("="*60)
    print("🚀 Max 9 RAG Agent - Complete Data Pipeline")
    print("="*60)
    
    # Step 1: Merge all data
    if not run_command("python scripts/merge_all_data.py", "Merging all data sources"):
        return
    
    # Step 2: Build vector index
    if not run_command("python scripts/build_index.py --input data/raw/max9_complete.json", "Building vector index"):
        return
    
    print("\n" + "="*60)
    print("✅ Pipeline complete! Ready to run the app.")
    print("="*60)
    print("\nTo start the app, run:")
    print("  python scripts/run_app.py")
    print("\nOr run Streamlit directly:")
    print("  streamlit run frontend/app.py")

if __name__ == '__main__':
    main()
