from rag.retriever import retrieve_relevant_chunks
from rag.generator import generate_response

def answer_question(collection_name:str,question:str,clinic_id:int):
    retrieved_chunks = retrieve_relevant_chunks(collection_name,question,clinic_id,3)
    if not retrieved_chunks:
        return {
            "answer": "Clinic knowledge base doesn't contain enough information regarding your question. Please contact our support",
            "sources": [],
        }

    filtered_chunks = filter_relevant_chunks(
        retrieved_chunks,
        distance_threshold=1.25
    )
    if not filtered_chunks:
        return {
            "answer": "Clinic knowledge base doesn't contain enough information regarding your question. Please contact our support",
            "sources": [],
        }
    context = "\n".join([
        f"{chunk.get('chunk')} (source: {chunk.get('source', 'unknown')}, document id: {chunk.get('document_id', 'unknown')})"
        for chunk in filtered_chunks
    ])

    answer = generate_response(question,context)
    response = {
        "answer":answer,
        "sources":[
            {
                "document_id":chunk.get("document_id","unknown"),
                "source":chunk.get("source","unknown"),
                "chunk_index": chunk.get("chunk_index", index),
                "chunk":chunk.get("chunk"),
                "distance":chunk.get("distance")
            }
            for index,chunk in enumerate(filtered_chunks)
        ]
    }
    return response

def filter_relevant_chunks(results, distance_threshold):
    filtered_chunks = []
    for chunk in results:
        if chunk.get("distance")>distance_threshold:
            continue

        filtered_chunks.append(chunk)

    return filtered_chunks
