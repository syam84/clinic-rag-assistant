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

chunked_details = ingest_document("greencare_categorized_v2","documents/facilities_and_accessibility.txt",101,"doc001","Facilities and Accessibility",100,1)
print(len(chunked_details))