from rag.chunker import chunk_text
from rag.document_loader import load_document
from rag.ingestion import ingest_document

"""contents = load_document("documents/blood_test_guidelines.txt")
chunks = chunk_text(contents,30,1)

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index}")
    print(chunk)

chunks = chunk_text(contents,30,0)

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index}")
    print(chunk)


chunks = chunk_text(contents,20,1)

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index}")
    print(chunk)"""

chunked_details = ingest_document("greencare_overlap","documents/greencare_clinic_knowledge_base.txt",101,"doc001","knowledge base",100,1)
print(len(chunked_details))