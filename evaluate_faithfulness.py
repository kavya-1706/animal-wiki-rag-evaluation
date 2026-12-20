# faithfulness
import csv
import json
from rag import answer_question

# load  test questions
with open("test_questions.json", "r", encoding="utf-8") as file:
    test_questions = json.load(file)

results=[]
for item in test_questions:
    question = item["question"]
    print(f"Evaluating: {question}")

    # same function used in  rag.py
    answer, chunks, metadata=answer_question(question)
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

# save results 
with open("faithfulness_review_promptchanged.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nSaved {len(results)} answers to faithfulness_review_promptchanged.csv")