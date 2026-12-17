from rag.vector_store import get_collection
from rank_bm25 import BM25Okapi
import re

def tokenize_text(document:str):
    tokens = re.findall(r"\b\w+\b", document.lower())
    return tokens

def get_clinic_documents(collection_name:str,clinic_id:int):
    collection = get_collection(collection_name)
    result = collection.get(
        where={"clinic_id":clinic_id},
        include=["documents","metadatas"]
    )
    return result

def build_bm25_index(collection_name:str,clinic_id: int):
    result = get_clinic_documents(collection_name,clinic_id)
    documents = result["documents"]
    metadatas = result["metadatas"]

    tokenized_docs = [tokenize_text(doc) for doc in documents]

    bm25 = BM25Okapi(tokenized_docs)

    return {
        "ids":result["ids"],
        "documents":documents,
        "metadatas":metadatas,
        "bm25_index":bm25
    }

def search_bm25(collection_name:str,question: str, clinic_id: int, top_k: int = 3):
    if top_k < 1:
        raise ValueError("top_k must be greater than 0")
    if(len(question)<4):
        raise ValueError("Questions is too short !")
    bm25_response= build_bm25_index(collection_name,clinic_id)
    documents = bm25_response["documents"]
    metadatas = bm25_response["metadatas"]
    bm25_index = bm25_response["bm25_index"]

    if not documents:
        return []
    
    tokenized_question = tokenize_text(question)
    scores = bm25_index.get_scores(tokenized_question)
   
    ranked_indices = sorted(
                        (index for index in range(len(scores)) if scores[index]>0),
                        key=lambda index: scores[index],
                        reverse=True,
                    )
   
    top_k_indexes = ranked_indices[:top_k]
    top_results = []
    for idx in top_k_indexes:
        metadata = metadatas[idx] if idx < len(metadatas) and metadatas[idx] else {}
        top_results.append({
            "id": bm25_response["ids"][idx],
            "document_id": metadata.get("document_id"),
            "source": metadata.get("source"),
            "chunk_index": metadata.get("chunk_index", idx),
            "chunk": documents[idx],
            "score": float(scores[idx]),
            "metadata": metadata,
        })

    return top_results
