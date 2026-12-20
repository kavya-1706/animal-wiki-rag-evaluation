import json
from langchain_text_splitters import RecursiveCharacterTextSplitter

# load the 25  documents
with open("wiki_animals.json", "r", encoding="utf-8") as file:
    docs = json.load(file)

# split text into chunks of up to 1000 characters per chunk
# with 200 character overlap between consecutive chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

chunks=[]
# for each article it splits the text 
# and builds one dictionary per chunk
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