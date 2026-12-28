from rag.retriever import retrieve_relevant_chunks
from rag.bm25_retriever import search_bm25

def reciprocal_rank_fusion(dense_results, bm25_results, top_k=3, k=60):
    fused_scores = {}
    for index,chunk_data in enumerate(dense_results,start=1):
        rrf_score = 1/(k+index)
        
        fused_scores[chunk_data["id"]] = (fused_scores.get(chunk_data["id"], 0) + rrf_score)

    for index,bm_chunk_data in enumerate(bm25_results,start=1):
        rrf_score = 1/(k+index)
                
        fused_scores[bm_chunk_data["id"]] = (fused_scores.get(bm_chunk_data["id"], 0) + rrf_score)

    sorted_scores = sorted(
                        fused_scores.items(),
                        key=lambda item: item[1],
                        reverse=True
                    )

    chunks_by_id = {}

    for result in dense_results:
        chunks_by_id[result["id"]] = result

    for result in bm25_results:
        chunks_by_id[result["id"]] = result

    top_scores = sorted_scores[:top_k]
    fused_data = []
    for chunk_id,rrf_score in top_scores:
        chunk_data = chunks_by_id[chunk_id]
        hybrid_item = {
            **chunk_data,
            "rrf_score": rrf_score
        }
        fused_data.append(hybrid_item)

    return fused_data

def retrieve_hybrid_chunks(collection_name: str,question: str,clinic_id: int,top_k: int = 3):
    dense_results = retrieve_relevant_chunks(collection_name,question,clinic_id,top_k)

    bm25_results = search_bm25(collection_name,question,clinic_id,top_k)

    hybrid_results = reciprocal_rank_fusion(dense_results,bm25_results,top_k)

    return hybrid_results