"""from rag.ingestion import ingest_document

ingest_result = ingest_document("greencare_no_overlap",file_path="documents/greencare_clinic_knowledge_base.txt",clinic_id=101,document_id='doc001',category="knowledgebase",chunk_size=100,overlap_sentences=0)
print("Inserted IDs:", ingest_result["ids"])
print("Number of chunks:", len(ingest_result["chunks"]))"""
from rag.assistant import answer_question
test_cases = [
    # 1. Direct factual questions
    {
        "question": "What are the clinic's weekday opening hours?",
        "answerable": True,
        "expected_chunks": [1]
    },
    {
        "question": "How can I book an appointment?",
        "answerable": True,
        "expected_chunks": [2]
    },
    {
        "question": "How early should I arrive for my appointment?",
        "answerable": True,
        "expected_chunks": [5]
    },
    {
        "question": "How many hours should I fast before a blood test?",
        "answerable": True,
        "expected_chunks": [7]
    },
    {
        "question": "What payment methods does the clinic accept?",
        "answerable": True,
        "expected_chunks": [15]
    },

    # 2. Paraphrased questions
    {
        "question": "Can I visit without booking in advance?",
        "answerable": True,
        "expected_chunks": [3]
    },
    {
        "question": "What should I do if I need to postpone my appointment?",
        "answerable": True,
        "expected_chunks": [3, 4]
    },
    {
        "question": "Can I drink water while fasting?",
        "answerable": True,
        "expected_chunks": [7]
    },
    {
        "question": "How do I find out whether my lab report is ready?",
        "answerable": True,
        "expected_chunks": [12]
    },
    {
        "question": "How far in advance should I request a prescription refill?",
        "answerable": True,
        "expected_chunks": [14]
    },

    # 3. Questions needing multiple pieces of information
    {
        "question": "What should I bring when registering as a new patient?",
        "answerable": True,
        "expected_chunks": [6]
    },
    {
        "question": "How can I cancel an appointment and how much notice is required?",
        "answerable": True,
        "expected_chunks": [4, 5]
    },
    {
        "question": "What should I do if I feel unwell before a fasting blood test?",
        "answerable": True,
        "expected_chunks": [9]
    },
    {
        "question": "What documents are needed to collect a laboratory report?",
        "answerable": True,
        "expected_chunks": [11]
    },
    {
        "question": "What are the pharmacy's opening hours on Saturdays?",
        "answerable": True,
        "expected_chunks": [12]
    },

    # 4. Similar terminology / potentially confusing questions
    {
        "question": "Can reception confirm whether a medicine is in stock?",
        "answerable": True,
        "expected_chunks": [14]
    },
    {
        "question": "Does the clinic automatically book follow-up appointments?",
        "answerable": True,
        "expected_chunks": [17]
    },
    {
        "question": "Can I collect a report using only my name?",
        "answerable": True,
        "expected_chunks": [11]
    },
    {
        "question": "Can I submit a complaint by telephone?",
        "answerable": True,
        "expected_chunks": [19]
    },
    {
        "question": "Is the clinic open on Sundays?",
        "answerable": True,
        "expected_chunks": [1]
    },

    # 5. Unanswerable questions
    {
        "question": "What is the consultation fee?",
        "answerable": False,
        "expected_chunks": []
    },
    {
        "question": "Does the clinic provide home blood collection?",
        "answerable": False,
        "expected_chunks": []
    },
    {
        "question": "What is the exact waiting time for a walk-in patient?",
        "answerable": False,
        "expected_chunks": []
    },
    {
        "question": "Which doctor is available tomorrow?",
        "answerable": False,
        "expected_chunks": []
    },
    {
        "question": "Does the pharmacy deliver medicines to patients' homes?",
        "answerable": False,
        "expected_chunks": []
    },
]
collection_name = "greencare_overlap"

for question_data in test_cases:
    question = question_data["question"]
    print(f"{question}\n")
    answer = answer_question(collection_name,question,101)
    print(answer)