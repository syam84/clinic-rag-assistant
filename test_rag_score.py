from rag.generator import generate_response
from rag.assistant import answer_question
from rag.retriever import retrieve_relevant_chunks
from rag.bm25_retriever import search_bm25
from rag.hybrid_retriever import reciprocal_rank_fusion

test_cases = [
    {
        "question": "Can I drink water before my blood test?",
        "expected_chunks": [0,],
        "answerable": True
    },
    {
        "question": "How early should I arrive?",
        "expected_chunks": [1],
        "answerable": True
    },
    {
        "question": "What is the cancellation policy?",
        "expected_chunks": [],
        "answerable": False
    },
    {
        "question": "Should I change my regular medication before a blood test?",
        "expected_chunks": [1],
        "answerable": True
    },
    {
        "question": "What should I do if I feel unwell before the test?",
        "expected_chunks": [2],
        "answerable": True
    },
    {
        "question": "Is plain water allowed during fasting?",
        "expected_chunks": [0],
        "answerable": True
    },
    {
        "question": "How many hours should I fast before a blood test?",
        "expected_chunks": [0],
        "answerable": True
    },
    {
        "question": "Can I take my usual medication before the test?",
        "expected_chunks": [1],
        "answerable": True
    },
    {
        "question": "Who should I contact if I have concerns about fasting?",
        "expected_chunks": [2],
        "answerable": True
    },
    {
        "question": "Does the clinic offer home blood collection?",
        "expected_chunks": [],
        "answerable": False
    },
    {
        "question": "Is it okay to take medicines when fasting?",
        "expected_chunks": [1],
        "answerable": True
    },
    {
        "question": "How can I contact the clinic?",
        "expected_chunks": [2],
        "answerable": True
    },
    {
        "question": "What will be my wait time?",
        "expected_chunks": [],
        "answerable": False
    },
    {
        "question": "What if I feel some discomfort while fasting?",
        "expected_chunks": [2],
        "answerable": True
    },
    {
        "question": "If water is permitted while fasting then is there any limitation?",
        "expected_chunks": [0],
        "answerable": True
    }
]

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

#collection_name = "clinic_knowledge_ingestion_no_overlap"
collection_name = "greencare_no_overlap"
def calculate_metrics(retrieved, expected):
    relevant = set(retrieved) & set(expected)

    precision = len(relevant) / len(retrieved) if retrieved else 0

    recall = len(relevant) / len(expected) if expected else None

    return {
        "precision": precision,
        "recall": recall,
        "false_positives": len(set(retrieved) - set(expected))
    }

for case in test_cases:
    question = case["question"]
    expected_chunks = case["expected_chunks"]
    dense_results = retrieve_relevant_chunks(collection_name,question,101,2)
    bm25_results = search_bm25(collection_name,question,101,2)
    hybrid_results = reciprocal_rank_fusion(
        dense_results,
        bm25_results,
        top_k=2
    )

    dense_chunks = [r["chunk_index"] for r in dense_results]
    bm25_chunks = [r["chunk_index"] for r in bm25_results]
    hybrid_chunks = [r["chunk_index"] for r in hybrid_results]

    print("Dense distances:", [
            result["distance"] for result in dense_results
        ])

    print("BM25 scores:", [
            result["score"] for result in bm25_results
        ])

    print("\nQuestion:", question)
    print("Dense:", dense_chunks)
    print("BM25:", bm25_chunks)
    print("Hybrid:", hybrid_chunks)
    print("Expected:", case["expected_chunks"])
    print("1. Dense Results\n")
    print(f"{calculate_metrics(dense_chunks,expected_chunks)}\n")
    print("2. BM25 Results\n")
    print(f"{calculate_metrics(bm25_chunks,expected_chunks)}\n")
    print("3. Hybrid Results\n")
    print(f"{calculate_metrics(hybrid_chunks,expected_chunks)}\n")