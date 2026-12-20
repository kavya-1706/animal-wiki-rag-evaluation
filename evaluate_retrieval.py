# retrieval- check that the right article was chosen
import json
import chromadb
from sentence_transformers import SentenceTransformer

# load  test questions
with open("test_questions.json", "r", encoding="utf-8") as file:
    test_questions = json.load(file)

# embedding model
model =SentenceTransformer("all-MiniLM-L6-v2")

# open the existing database with vectors
client=chromadb.PersistentClient(path="chroma_db")
collection=client.get_collection(name="animal_chunks")

hits=0
k=3

for item in test_questions:
    question=item["question"]
    expected= item["expected_document"]

    # convert the question into a numeric embedding
    question_embedding = model.encode([question]).tolist()

    # retrieve the top 3 chunks
    results=collection.query(query_embeddings=question_embedding,n_results=k)

    retrieved_titles=[metadata["title"]
        for metadata in results["metadatas"][0]
    ]

    # check if the expected document was retrieved
    hit=expected in retrieved_titles

    if hit:
        hits+= 1

    print(f"\nQuestion: {question}")
    print(f"Expected document: {expected}")
    print(f"Retrieved documents: {retrieved_titles}")
    print(f"Result: {'HIT' if hit else 'MISS'}")
    if not hit:
        print("\nRetrieved chunks for the missed question:")
        for title, text in zip(
            retrieved_titles,
            results["documents"][0]
        ):
            print(f"\nDocument: {title}")
            print(text)

# calculate hit-rate across all questions = hits/number of questions
hit_rate=hits/len(test_questions)

print("\n\n")
print(f"Total questions: {len(test_questions)}")
print(f"Hits: {hits}")
print(f"Document-level hit-rate@{k}: {hit_rate:.2%}")