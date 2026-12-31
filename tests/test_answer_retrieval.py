from rag.assistant import answer_question
from rag.retrieval_service import retrieve_with_fallback

def test_answer_question_returns_fallback_when_retrieval_is_empty(monkeypatch):
    question = "Which doctor is on duty today?"

    def fake_classify_question(question):
        return "General"

    monkeypatch.setattr(
        "rag.assistant.classify_question",
        fake_classify_question
    )

    def fake_retrieve_with_fallback(*args, **kwargs):
            return []
    
    monkeypatch.setattr(
        "rag.assistant.retrieve_with_fallback",
        fake_retrieve_with_fallback
    )

    answer = answer_question('greencare_categorized_v2',question,101)

    assert answer["sources"] == []
    assert answer["answer"] == "Clinic knowledge base doesn't contain enough information regarding your question. Please contact our support"

def test_answer_question_generates_answer_from_retrieved_chunk(monkeypatch):
    question = "What time does the pharmacy close?"
    chunk = {
        "chunk": "The pharmacy is open Monday to Friday until 5:30 PM.",
        "source": "documents/pharmacy.txt",
        "document_id": "pharmacy-v2",
        "chunk_index": 0,
        "distance": 0.3,
    }

    # Pretend the classifier picked the Pharmacy category.
    monkeypatch.setattr(
        "rag.assistant.classify_question",
        lambda question: "Pharmacy",
    )

    # Pretend retrieval found one relevant chunk and verify the handoff inputs.
    def fake_retrieve_with_fallback(
        collection_name,
        received_question,
        clinic_id,
        category,
        top_k,
        distance_threshold,
    ):
        assert collection_name == "greencare_categorized_v2"
        assert received_question == question
        assert clinic_id == 101
        assert category == "Pharmacy"
        assert top_k == 3
        assert distance_threshold == 1.35
        return [chunk]

    monkeypatch.setattr(
        "rag.assistant.retrieve_with_fallback",
        fake_retrieve_with_fallback,
    )

    # Check that the chunk reaches the generator, then return a fixed answer.
    def fake_generate_response(received_question, context):
        assert received_question == question
        assert "5:30 PM" in context
        return "The pharmacy closes at 5:30 PM on weekdays."

    monkeypatch.setattr(
        "rag.assistant.generate_response",
        fake_generate_response,
    )

    result = answer_question("greencare_categorized_v2", question, 101)

    assert result["answer"] == "The pharmacy closes at 5:30 PM on weekdays."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["source"] == "documents/pharmacy.txt"

def test_retrieve_with_fallback_retries_without_category(monkeypatch):
    question = "Is water allowed during fasting?"
    lab_chunk = {
        "chunk": "Water is generally permitted during fasting unless instructed otherwise.",
        "source": "documents/laboratory.txt",
        "document_id": "laboratory-v2",
        "chunk_index": 0,
        "distance": 0.7,
    }
    retrieval_metadata = []

    def fake_retrieve_relevant_chunks(
        collection_name,
        received_question,
        clinic_id,
        top_k=3,
        metadata=None,
    ):
        assert collection_name == "greencare_categorized_v2"
        assert received_question == question
        assert clinic_id == 101
        assert top_k == 3
        retrieval_metadata.append(metadata)

        if metadata == {"category": "Pharmacy"}:
            # This filtered result is too far away and will be dropped.
            return [{**lab_chunk, "distance": 1.5}]

        # The unfiltered retry finds the relevant Laboratory chunk.
        return [lab_chunk]

    monkeypatch.setattr(
        "rag.retrieval_service.retrieve_relevant_chunks",
        fake_retrieve_relevant_chunks,
    )

    result = retrieve_with_fallback(
        collection_name="greencare_categorized_v2",
        question=question,
        clinic_id=101,
        category="Pharmacy",
        top_k=3,
        distance_threshold=1.35,
    )

    assert retrieval_metadata == [{"category": "Pharmacy"}, None]
    assert result == [lab_chunk]


def test_retrieve_with_fallback_returns_category_match_without_retry(monkeypatch):
    question = "What time does the pharmacy close?"
    pharmacy_chunk = {
        "chunk": "The pharmacy is open Monday to Friday until 5:30 PM.",
        "source": "documents/pharmacy.txt",
        "document_id": "pharmacy-v2",
        "chunk_index": 0,
        "distance": 0.7,
    }
    retrieval_metadata = []

    def fake_retrieve_relevant_chunks(
        collection_name,
        received_question,
        clinic_id,
        top_k=3,
        metadata=None,
    ):
        assert collection_name == "greencare_categorized_v2"
        assert received_question == question
        assert clinic_id == 101
        assert top_k == 3
        retrieval_metadata.append(metadata)
        return [pharmacy_chunk]

    monkeypatch.setattr(
        "rag.retrieval_service.retrieve_relevant_chunks",
        fake_retrieve_relevant_chunks,
    )

    result = retrieve_with_fallback(
        collection_name="greencare_categorized_v2",
        question=question,
        clinic_id=101,
        category="Pharmacy",
        top_k=3,
        distance_threshold=1.35,
    )

    assert retrieval_metadata == [{"category": "Pharmacy"}]
    assert result == [pharmacy_chunk]
