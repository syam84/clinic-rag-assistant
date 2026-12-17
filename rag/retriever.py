from rag.embedding import generate_query_embedding
from rag.vector_store import get_top_answers

def retrieve_relevant_chunks(collection_name:str,question:str, clinic_id:int,top_k:int=3,metadata:dict|None=None):
    question_embedding = generate_query_embedding(question)
    results = get_top_answers(collection_name,question_embedding,clinic_id,top_k,metadata)

    normalised_results = []
    for index,chunk in enumerate(results["documents"][0]):
        chunk_metadata = results["metadatas"][0][index]
        normalised_results.append({
            "id": results["ids"][0][index],
            "document_id": chunk_metadata["document_id"],
            "source": chunk_metadata.get("source"),
            "chunk_index": chunk_metadata.get("chunk_index", index),
            "chunk": chunk,
            "distance": float(results["distances"][0][index]),
            "metadata": chunk_metadata,
        })

    return normalised_results