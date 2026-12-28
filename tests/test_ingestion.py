import pytest
from rag.ingestion import ingest_document
import numpy as np

collection_name = "greencare_overlap"

def test_ingest_document_with_wrong_category(monkeypatch):
    def fake_load_document(file_path):
        raise ValueError("load_document should not be called")

    monkeypatch.setattr(
        "rag.ingestion.load_document",
        fake_load_document
    )
    with pytest.raises(ValueError,match="Mentioned Category is not Supported!!!"):
        ingest_document(collection_name,"documents/documents/greencare_clinic_knowledge_base.txt",101,"Doc001","Test") 

def test_ingest_document_with_category(monkeypatch):
    def fake_load_document(file_path):
            return """Patients may need to fast for 8–12 hours before certain blood tests. Water is generally permitted during fasting.
                        Patients taking regular medication should consult their doctor before making any changes to their medication.

                        Patients should arrive at the clinic 15 minutes before their scheduled blood test.

                        If a patient feels unwell or has any concerns about fasting, they should contact the clinic before the test."""
    monkeypatch.setattr(
            "rag.ingestion.load_document",
            fake_load_document
        )

    def fake_generate_embeddings(chunked_content):
        return np.zeros((len(chunked_content), 384))
    
    monkeypatch.setattr(
                "rag.ingestion.generate_embeddings",
                fake_generate_embeddings
            )
    
    def fake_add_documents(collection_name,chunked_content,metadata,embeddings):
        return [f"id-{index}" for index in range(len(chunked_content))]

    monkeypatch.setattr(
        "rag.ingestion.add_documents",
        fake_add_documents
    )
    result = ingest_document(collection_name,"documents/documents/greencare_clinic_knowledge_base.txt",101,"Doc001"," pharmacy ") 
    metadata = result["metadata"]

    assert all(
            item["category"] == "Pharmacy"
        for item in metadata
    )
        