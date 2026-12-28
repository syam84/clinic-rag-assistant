from rag.document_loader import load_document
from rag.chunker import chunk_text
from rag.embedding import generate_embeddings
from rag.vector_store import add_documents
from rag.categories import normalize_category

def prepare_metadata(clinic_id,document_id,category,source,number_of_chunks) -> list[dict]:
    if number_of_chunks < 0:
        raise ValueError("number_of_chunks cannot be negative")
    return [
        {
            "clinic_id": clinic_id,
            "document_id": document_id,
            "category": category,
            "source": source,
            "chunk_index": index
        }
        for index in range(number_of_chunks)
    ]
def ingest_document(
    collection_name:str,
    file_path: str,
    clinic_id: int,
    document_id: str,
    category: str,
    chunk_size: int = 150,
    overlap_sentences: int = 1,
):
    category = normalize_category(category)
    contents = load_document(file_path)
    chunked_content = chunk_text(contents,chunk_size,overlap_sentences)
    if not chunked_content:
        raise ValueError("No chunks generated from document")
    embeddings = generate_embeddings(chunked_content)
    if len(embeddings)<1 :
        raise ValueError("Empty Embeddings")
    metadata = prepare_metadata(clinic_id,document_id,category,source=file_path,number_of_chunks=len(chunked_content))
    ids = add_documents(collection_name,chunked_content,metadata,embeddings)
    return {
        "chunks": chunked_content,
        "embeddings":embeddings,
        "metadata":metadata,
        "ids":ids
    }

