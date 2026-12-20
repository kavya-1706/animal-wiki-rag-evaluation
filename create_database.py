import json

import chromadb
from sentence_transformers import SentenceTransformer

# load the chunks from json
with open("animal_chunks.json", "r", encoding="utf-8") as file:
    chunks =json.load(file)

# load the embedding model- turns text into numbered vectors
model=SentenceTransformer("all-MiniLM-L6-v2")

# create a local Chroma database
client=chromadb.PersistentClient(path="chroma_db")

collection =client.get_or_create_collection(
    name="animal_chunks",metadata={"hnsw:space": "cosine"}  # cosine similarity
)

# to process chunks in batches of 100 at a time
batch_size=100

for start in range(0, len(chunks),batch_size):
    batch=chunks[start:start + batch_size]
    texts =[chunk["text"] for chunk in batch]

    # convert the text into embeddings
    embeddings=model.encode(texts).tolist()

    # to store the text, embeddings, and  information
    # upsert- insert if new/update if id is already there
    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in batch],
        documents=texts,
        embeddings=embeddings,
        metadatas=[
            {"title": chunk["title"],
                "url": chunk["url"],
                "revision_id": chunk["revision_id"]
            }
            for chunk in batch
        ]
    )

    print(f"Processed {min(start + batch_size, len(chunks))}/{len(chunks)} chunks")

print(f"\nDone! Database contains {collection.count()} chunks.")