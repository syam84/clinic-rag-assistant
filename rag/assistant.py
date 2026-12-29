from rag.generator import generate_response
from rag.retrieval_service import retrieve_with_fallback
from rag.question_classifier import classify_question

def answer_question(collection_name:str,question:str,clinic_id:int):
    category = classify_question(question)
    filtered_chunks = retrieve_with_fallback(collection_name,question,clinic_id,category,3,1.35)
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


