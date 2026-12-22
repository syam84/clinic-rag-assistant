from rag.evaluator import evaluate_answer
from pathlib import Path
from groq import RateLimitError
import json

EVALUATION_RESULTS_FILE = Path("rag_evaluation_scores.json")

if EVALUATION_RESULTS_FILE.exists():
    with open(EVALUATION_RESULTS_FILE, "r") as file:
        evaluation_results = json.load(file)
else:
    evaluation_results = []

    with open(EVALUATION_RESULTS_FILE, "w") as file:
        json.dump(evaluation_results, file, indent=4)

completed_ids = {
    item["id"] for item in evaluation_results
}

file_path = "rag_evaluation_results.json"
with open(file_path,"r",encoding="utf-8") as file:
    contents = file.read()

if not contents.strip():
    raise ValueError("File contains no extractable texts")

records = json.loads(contents)
if not isinstance(records, list):
    raise ValueError("Expected a JSON array of evaluation records")

for index, rag_response_data in enumerate(records):
    record_id = rag_response_data["id"]

    if record_id in completed_ids:
        print(f"Skipping question {record_id} - already evaluated")
        continue
    try:
        context = "\n".join(src["chunk"] for src in rag_response_data["sources"] )
        evaluation_data = evaluate_answer(rag_response_data["question"],rag_response_data["reference_answer"],rag_response_data["generated_answer"],context,rag_response_data["answerable"])
        evaluation_results.append({
            "id": rag_response_data.get("id", index),
            "evaluation": evaluation_data,
        })
        with open(EVALUATION_RESULTS_FILE, "w",encoding="utf-8") as file:
                json.dump(evaluation_results, file, indent=4)
    
    except RateLimitError as error:
            print("Groq rate limit reached.")
            print(error)
            print("Progress saved. Run this script again later.")
            break

