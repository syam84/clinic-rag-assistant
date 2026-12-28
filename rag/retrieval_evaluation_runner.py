import json
from pathlib import Path

from rag.retrieval_evaluator import (
    calculate_precision_at_k,
    calculate_recall_at_k,
    calculate_reciprocal_rank,
    calculate_mrr
)

def load_evaluation_results(file_path: Path) -> list[dict]:
    try:
        with open(file_path,"r",encoding="utf-8") as file:
            result_json = json.load(file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File not found at {file_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {file_path}") from exc
    if not isinstance(result_json, list):
        raise ValueError(f"Expected a JSON list in {file_path}, got {type(result_json).__name__}")

    return result_json

def extract_retrieved_chunk_indexes(sources: list[dict]) -> list[int]:
    chunk_indexes = []
    for source in sources:
        chunk_indexes.append(source["chunk_index"])

    return chunk_indexes

def evaluate_retrieval_question(record: dict, k: int = 3) -> dict:
    if not record["answerable"]:
        raise ValueError("The question is not answerable !!!")
    
    expected_chunks = record["expected_chunks"]
    retrieved_chunks = extract_retrieved_chunk_indexes(record["sources"])

    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,k)
    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,k)
    reciprocal_ranks = calculate_reciprocal_rank(expected_chunks,retrieved_chunks,k)
    return {
        f"precision_at_{k}": precision,
        f"recall_at_{k}": recall,
        "reciprocal_rank": reciprocal_ranks
    }

def aggregate_retrieval_metrics(question_results: list[dict], k: int) -> dict:
    if k < 1:
        raise ValueError("k must be greater than 0")

    if not question_results:
        return {
            f"mean_precision_at_{k}": 0.0,
            f"mean_recall_at_{k}": 0.0,
            "mrr": 0.0,
            "total_questions": 0
        }

    precision = [r[f"precision_at_{k}"] for r in question_results]
    recall = [r[f"recall_at_{k}"] for r in question_results]
    reciprocal_ranks = [r["reciprocal_rank"] for r in question_results]

    return {
        f"mean_precision_at_{k}": calculate_mrr(precision),
        f"mean_recall_at_{k}": calculate_mrr(recall),
        "mrr": calculate_mrr(reciprocal_ranks),
        "total_questions": len(question_results)
    }

def run_retrieval_evaluation(file_path: Path, k: int = 3) -> dict:
    answer_json = load_evaluation_results(file_path)
    question_results = []

    for record in answer_json:
        if not record["answerable"]:
            continue

        evaluation_result = evaluate_retrieval_question(record,k)
        question_results.append(evaluation_result)


    aggregate_results = aggregate_retrieval_metrics(question_results,k)

    return aggregate_results
