import csv
import json

from rag import answer_question

# Load your existing test questions
with open("test_questions.json", "r", encoding="utf-8") as file:
    test_questions = json.load(file)

results = []

for item in test_questions:
    question = item["question"]
    print(f"Evaluating: {question}")

    # This is the same function used by your RAG system
    answer, chunks, metadata = answer_question(question)

    results.append({
        "question": question,
        "answer": answer,
        "retrieved_context": "\n\n--- NEXT CHUNK ---\n\n".join(chunks),
        "source_titles": ", ".join(
            source["title"] for source in metadata
        ),
        "total_claims": "",
        "supported_claims": "",
        "notes": ""
    })

# Save results for manual review
with open("faithfulness_review_promptchanged.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nSaved {len(results)} answers to faithfulness_review_promptchanged.csv")