from rag.retriever import retrieve_relevant_chunks
from rag.retrieval_filters import filter_relevant_chunks

def retrieve_with_fallback(
    collection_name: str,
    question: str,
    clinic_id: int,
    category: str | None,
    top_k: int = 3,
    distance_threshold: float = 1.25
):
    metadata = None
    if category:
        metadata = {"category": category}

    retrieved_chunks = retrieve_relevant_chunks(collection_name,question,clinic_id,top_k,metadata)
    
    
    filtered_chunks = filter_relevant_chunks(
        retrieved_chunks,
        distance_threshold
    )
    if not filtered_chunks:
         retrieved_chunks = retrieve_relevant_chunks(collection_name,question,clinic_id,top_k)
         filtered_chunks = filter_relevant_chunks(
                                retrieved_chunks,
                                distance_threshold
                            )



    if not filtered_chunks:
        return []

    return filtered_chunks