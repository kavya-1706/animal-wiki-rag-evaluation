# llm judge

import csv
import json
import ollama

INPUT_FILE ="faithfulness_review_promptchanged.csv"
OUTPUT_FILE ="faithfulness_judged_qwen_promptchanged.csv"

def judge_answer(question, answer, context):
    prompt = f"""
You are evaluating the faithfulness of an answer.

A claim is supported ONLY if it can be inferred from the context.
Do not use your own knowledge.

Break the answer into individual factual claims.
For each claim, decide whether it is supported by the context.

If the answer contains no factual claims, return an empty list.

Return ONLY valid JSON in this format:
{{
  "claims": [
    {{
      "claim": "A factual statement from the answer",
      "supported": true,
      "reason": "Brief explanation"
    }}
  ]
}}

Question: {question}

Context:
{context}

Answer:
{answer}
"""

    response=ollama.chat(
      model="qwen2.5:7b",
        messages=[{"role": "user", "content": prompt}],
        format="json",
        options={"temperature": 0}
    )

    return json.loads(response["message"]["content"])


with open(INPUT_FILE,"r", encoding="utf-8-sig", newline="") as file:
    rows=list(csv.DictReader(file))

judged_rows=[]

for row in rows:
    print(f"Judging: {row['question']}")

    try:
        result = judge_answer(
            row["question"],
            row["answer"],
            row["retrieved_context"]
        )

        claims = result["claims"]

        # check that the judge returned the expected structure
        if not isinstance(claims, list):
            raise ValueError("'claims' is not a list")

        for claim in claims:
            if not isinstance(claim, dict):
                raise ValueError("A claim is not an object")
            if not isinstance(claim.get("claim"), str):
                raise ValueError("Missing claim text")
            if type(claim.get("supported")) is not bool:
                raise ValueError("'supported' is not true or false")
            if not isinstance(claim.get("reason"), str):
                raise ValueError("Missing reason")

        total = len(claims)
        supported = sum(claim["supported"] for claim in claims)

        row["total_claims"] = total
        row["supported_claims"] = supported
        row["faithfulness_score"] = supported / total if total else ""
        row["judge_claims"] = json.dumps(claims, ensure_ascii=False)
        row["judge_status"] = "scored" if total else "no_claims"

    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        row["total_claims"] = ""
        row["supported_claims"] = ""
        row["faithfulness_score"] = ""
        row["judge_claims"] = ""
        row["judge_status"] = f"error: {error}"

    judged_rows.append(row)

with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=judged_rows[0].keys())
    writer.writeheader()
    writer.writerows(judged_rows)

# average only the rows that received a score
scores = [
    row["faithfulness_score"]
    for row in judged_rows
    if row["judge_status"] == "scored"
]

print(f"\nSaved results to {OUTPUT_FILE}")
print(f"Scored: {len(scores)} / {len(judged_rows)} answers")

if scores:
    print(f"Average faithfulness: {sum(scores) / len(scores):.2%}")
else:
    print("No answers were scored. Check the judge_status column.")