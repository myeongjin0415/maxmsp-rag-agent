#!/usr/bin/env python3
"""
Run the MaxMSP RAG Agent application

Usage:
    python scripts/run_app.py
"""
import subprocess
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
os.chdir(project_root)


def main():
    from dotenv import load_dotenv
    load_dotenv()
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not found")
        print("   Create a .env file with: OPENAI_API_KEY=your-key-here\n")
    
    vectordb_path = project_root / "data" / "vectordb"
    if not vectordb_path.exists() or not any(vectordb_path.iterdir()):
        print("⚠️  Warning: Vector index not found")
        print("   Run: python scripts/build_index.py\n")
    
    print("🚀 Starting MaxMSP RAG Agent...")
    print("   Open http://localhost:8501 in your browser\n")
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "frontend/app.py",
        "--server.port", "8501"
    ])


if __name__ == "__main__":
    main()