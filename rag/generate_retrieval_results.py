import json
from pathlib import Path
from rag.retriever import retrieve_relevant_chunks
from rag.bm25_retriever import search_bm25
from rag.hybrid_retriever import retrieve_hybrid_chunks

collection_name = "greencare_overlap"

def generate_retrieval_results(input_file: Path, output_file: Path, retriever):
    try:
        with open(input_file,"r",encoding="utf-8") as file:
            result_json = json.load(file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File not found at {input_file}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {input_file}") from exc
    if not isinstance(result_json, list):
        raise ValueError(f"Expected a JSON list in {input_file}, got {type(result_json).__name__}")

    results = []
    for record in result_json:
        retrieved_chunks = retriever(collection_name,record["question"],101,3)
        sources = []
        for chunk in retrieved_chunks:
            result = {
                "document_id": chunk["document_id"],
                "source": chunk["source"],
                "chunk_index": chunk["chunk_index"],
                "chunk": chunk["chunk"]
            }
            sources.append(result)

        record["sources"] = sources
        results.append(record)

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    generate_retrieval_results(
        Path("rag_evaluation_results.json"),
        Path("rag_evaluation_results_bm25.json"),
        search_bm25
    )