import chromadb
from sentence_transformers import SentenceTransformer

# Load the same model used to create the database
model = SentenceTransformer("all-MiniLM-L6-v2")

# Open the existing database
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection(name="animal_chunks")

question = "What do polar bears eat?"

# Convert the question into an embedding
question_embedding = model.encode([question]).tolist()

# Find the 3 most similar chunks
results = collection.query(
    query_embeddings=question_embedding,
    n_results=3
)

print(f"Question: {question}\n")

for i in range(len(results["ids"][0])):
    print(f"Result {i + 1}")
    print("Animal:", results["metadatas"][0][i]["title"])
    print("Text:", results["documents"][0][i])
    print()