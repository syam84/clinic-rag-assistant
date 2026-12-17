from rag.retriever import retrieve_relevant_chunks

test_cases = [
    {
        "question": "Can I drink water before my blood test?",
        "expected_chunks": [0, 1],
        "answerable": True
    },

    {
        "question": "How early should I arrive?",
        "expected_chunks": [2,3],
        "answerable": True
    },
    {
        "question": "What is the cancellation policy?",
        "expected_chunks": [],
        "answerable": False
    },
     {
        "question": "Should I change regular medication?",
        "expected_chunks": [2],
        "answerable": True
    },
    {
        "question": "What should I do if I feel unwell?",
        "expected_chunks": [3],
        "answerable": True
    }
]
for i in range(3):
    top_k = i+1
    print("Top K:",top_k)
    print("-" * 10)
    for case in test_cases:
        relevent_response = retrieve_relevant_chunks(case.get("question"),101,top_k)
        documents = relevent_response["documents"][0]
        metadatas = relevent_response["metadatas"][0]
        actual_chunks = [
            metadata["chunk_index"]
            for metadata in metadatas
        ]
        relevant_found = set(actual_chunks).intersection(
            set(case["expected_chunks"])
        )
        if case["answerable"]:
            recall = len(relevant_found) / len(case["expected_chunks"])
            precision = len(relevant_found) / len(actual_chunks) if actual_chunks else 0
        else:
            recall = "N/A"
            precision = 0

        print("Question:", case["question"])
        print("Expected:", case["expected_chunks"])
        print("Actual:", actual_chunks)
        print("Recall:", recall)
        print("Precision:", precision)
        print("Actual:", actual_chunks)
        print("Distances:", relevent_response["distances"][0])
        print("-" * 50)