import json
with open("wiki_animals.json", "r", encoding="utf-8") as file:
    docs = json.load(file)

print("Number of documents:", len(docs))

for doc in docs:
    print(f"{doc['title']}: {len(doc['text'])} characters")