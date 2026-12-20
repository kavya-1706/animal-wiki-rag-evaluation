import chromadb
import ollama
from sentence_transformers import SentenceTransformer

# Load the same embedding model used for the documents
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Open the existing database
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection(name="animal_chunks")


def answer_question(question):
    # 1. Convert the question into an embedding
    question_embedding = embedding_model.encode([question]).tolist()

    # 2. Retrieve the top 3 chunks
    results = collection.query(
        query_embeddings=question_embedding,
        n_results=3
    )

    chunks = results["documents"][0]
    metadata = results["metadatas"][0]

    # 3. Combine the chunks into one context
    context = "\n\n".join(chunks)

    # 4. Send the question and context to the LLM
    prompt = f"""Answer the question using only the context below.

- Answer the specific question directly.
- Do not change or assume details such as names, numbers, or male/female.
- Preserve qualifications such as "rarely" or "occasionally".
- If the context does not contain enough information, say "I don't know".
- Do not use outside knowledge.

Context:
{context}

Question: {question}
Answer:"""

    response = ollama.chat(
        model="gemma3:1b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    answer = response["message"]["content"]

    return answer, chunks, metadata


if __name__ == "__main__":
    question = input("Ask a question about animals: ")

    answer, chunks, metadata = answer_question(question)

    print("\nAnswer:")
    print(answer)

    print("\nSources retrieved:")
    for source in metadata:
        print(f"- {source['title']}: {source['url']}")