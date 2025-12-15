"""Debug search quality"""
import json
import sys
sys.path.insert(0, '.')

# 1. Check if jweb exists in raw data
print("=" * 60)
print("1. Checking raw data for 'jweb'...")
print("=" * 60)

data = json.load(open('data/raw/max9_complete.json', 'r', encoding='utf-8'))
matches = [d for d in data if 'jweb' in d.get('content', '').lower() or 'jweb' in d.get('title', '').lower()]
print(f"jweb 관련 문서: {len(matches)}개")
for m in matches[:10]:
    print(f"  - {m.get('title', '')[:60]}")

# 2. Test vector search
print("\n" + "=" * 60)
print("2. Testing vector search...")
print("=" * 60)

from dotenv import load_dotenv
load_dotenv()

from src.retrieval.retriever import create_retriever

retriever = create_retriever(
    persist_directory="./data/vectordb",
    collection_name="maxmsp_docs"
)

query = "jweb~ 오브젝트"
results = retriever.retrieve(query, top_k=10)

print(f"\nQuery: {query}")
print(f"Results: {len(results)}")
for i, r in enumerate(results, 1):
    print(f"\n{i}. {r.metadata.get('title', 'Unknown')[:50]}")
    print(f"   Score: {r.score:.3f}")
    print(f"   Content preview: {r.text[:100]}...")

# 3. Check if the problem is embedding or data
print("\n" + "=" * 60)
print("3. Checking indexed chunks for 'jweb'...")
print("=" * 60)

from src.retrieval.vector_store import VectorStore
store = VectorStore(persist_directory="./data/vectordb", collection_name="maxmsp_docs")

# Get all documents mentioning jweb
result = store.collection.get(
    where_document={"$contains": "jweb"},
    limit=10
)
print(f"Chunks containing 'jweb': {len(result['ids'])}")
for i, doc in enumerate(result['documents'][:5] if result['documents'] else []):
    print(f"\n{i+1}. {doc[:150]}...")
