from rag.ingestion import ingest_document
from rag.vector_store import get_documents
from rag.retriever import retrieve_relevant_chunks
from rag.bm25_retriever import search_bm25
from rag.hybrid_retriever import reciprocal_rank_fusion

"""result = retrieve_relevant_chunks("Can I have water before my blood test",101,3)

for index, document in enumerate(result["documents"][0]):
    print(f"\nResult {index + 1}")
    print(document)
    print("Distance:", result["distances"][0][index])
"""
question = "Can I drink water before my blood test?"

dense_results = retrieve_relevant_chunks(question, 101)
bm25_results = search_bm25(question, 101)

print("DENSE")
for result in dense_results:
    print(result["id"], result["chunk_index"])

print("BM25")
for result in bm25_results:
    print(result["id"], result["chunk_index"])

hybrid_result = reciprocal_rank_fusion(dense_results,bm25_results)
for result in hybrid_result:
    print(
        result["chunk_index"],
        result["rrf_score"],
        result["chunk"]
    )

