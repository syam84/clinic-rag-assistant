from rag.vector_store import get_collection,get_documents

"""documents = get_documents("greencare_overlap","doc001")

print(documents["ids"])

result = get_documents("greencare_overlap", "doc001")

for metadata, chunk in zip(result["metadatas"], result["documents"]):
    print(f"\nChunk: {metadata['chunk_index']}")
    print(chunk)
    print("-" * 80)

from pathlib import Path
from rag.retrieval_evaluation_runner import run_retrieval_evaluation

result = run_retrieval_evaluation(
    Path("rag_evaluation_results_hybrid.json"),
    k=3
)

print(result)"""

from rag.vector_store import get_collection

collection = get_collection("greencare_categorized_v2")
stored = collection.get(limit=5, include=["metadatas"])
print(stored["metadatas"])