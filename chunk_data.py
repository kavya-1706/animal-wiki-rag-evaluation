import json
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load the 25 Wikipedia documents
with open("wiki_animals.json", "r", encoding="utf-8") as file:
    docs = json.load(file)

# Split text into chunks of up to 1,000 characters,
# with some overlap between consecutive chunks.
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

chunks = []

for doc in docs:
    texts = splitter.split_text(doc["text"])

    for i, text in enumerate(texts):
        chunks.append({
            "chunk_id": f"{doc['title']}_{i}",
            "title": doc["title"],
            "text": text,
            "url": doc["url"],
            "revision_id": doc["revision_id"]
        })

with open("animal_chunks.json", "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=2, ensure_ascii=False)

print(f"Created {len(chunks)} chunks from {len(docs)} documents.")
print("\nExample chunk:")
print(chunks[0]["text"])