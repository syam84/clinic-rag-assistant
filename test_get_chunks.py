from rag.question_classifier import classify_question
from rag.retriever import retrieve_relevant_chunks


classification = classify_question("Which doctor is on duty today?")
print(classification)

"""chunks = retrieve_relevant_chunks(
    collection_name="greencare_categorized_v2",
    question="Where is the accessible entrance?",
    clinic_id=101,
    top_k=3,
    metadata={"category": "Facilities And Accessibility"},
)

for chunk in chunks:
    print(chunk["distance"], chunk["source"], chunk["chunk"])"""