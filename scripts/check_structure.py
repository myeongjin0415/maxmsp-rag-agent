import json

# Check structure
with open('data/raw/max9_docs_backup.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

print(f"Type: {type(d)}")
if isinstance(d, list):
    print(f"Length: {len(d)}")
    print(f"First item type: {type(d[0])}")
    if isinstance(d[0], dict):
        print(f"First item keys: {d[0].keys()}")
    else:
        print(f"First item: {d[0][:100]}")
elif isinstance(d, dict):
    print(f"Keys: {d.keys()}")
