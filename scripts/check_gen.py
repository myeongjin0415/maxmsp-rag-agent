import json

data = json.load(open('data/raw/max9_gen_docs.json', encoding='utf-8'))
print(f"Total documents: {len(data)}")
print(f"Total chars: {sum(len(d['content']) for d in data):,}")

cats = {}
for d in data:
    cats[d['category']] = cats.get(d['category'], 0) + 1

print("\nBy category:")
for k, v in sorted(cats.items()):
    print(f"  {k}: {v}")

print("\nDocument titles:")
for d in data:
    print(f"  - {d['title'][:60]}")
