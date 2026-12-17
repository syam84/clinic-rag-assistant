import chromadb
import uuid

client = chromadb.PersistentClient(
    path="./chroma_db"
)

def get_collection(collection_name:str):
    collection = client.get_or_create_collection(collection_name)
    return collection

def add_documents(collection_name,document_chunks,metadatas,embeddings):
    if document_chunks is None or metadatas is None or embeddings is None:
        raise ValueError("Inputs cannot be None")

    if not document_chunks or not metadatas or len(embeddings) == 0:
        raise ValueError("Input lists cannot be empty")

    if not (len(document_chunks) == len(metadatas) == len(embeddings)):
        raise ValueError("Input lengths do not match")
    
    if any(not isinstance(chunk, str) or not chunk.strip() for chunk in document_chunks):
        raise ValueError("document_chunks cannot contain empty or whitespace-only strings")

    if any(not isinstance(meta, dict) for meta in metadatas):
        raise ValueError("All entries in metadatas must be dictionaries")

    ids = [str(uuid.uuid4()) for index in range(len(document_chunks))]

    collection = get_collection(collection_name)
    
    collection.add(
        ids=ids,
        documents=document_chunks,
        metadatas=metadatas,
        embeddings=embeddings.tolist()
    )
    return ids

def get_documents(collection_name,document_id):
    collection = get_collection(collection_name)
    result = collection.get(
        where={"document_id":document_id}
    )
    return result

def get_top_answers(collection_name,question_embedding,clinic_id,top_k=3,metadata: dict | None = None):
    if top_k < 1:
        raise ValueError("top_k must be greater than 0")
    conditions = [{"clinic_id":clinic_id}]
    if metadata:
        for key, value in metadata.items():
            conditions.append({key: value})
    if len(conditions) == 1:
        where_filter = conditions[0]
    else:
        where_filter = {"$and": conditions}

    collection = get_collection(collection_name)
    return collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k,
            where=where_filter
        )

