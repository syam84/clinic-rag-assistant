def calculate_precision_at_k(expected_chunks: list[int], retrieved_chunks: list[int],k:int) -> float:
    if k<1 :
        raise ValueError("Expecting a positive number for the top chunks")

    top_k = retrieved_chunks[:k]
    if not top_k:
        return 0.0

    expected_set = set(expected_chunks)
    hits = len(set(top_k) & expected_set)  # unique relevant chunks in top-k
    return hits / len(top_k)

def calculate_recall_at_k(expected_chunks: list[int],retrieved_chunks: list[int],k: int) -> float:
    if k<1 :
        raise ValueError("Expecting a positive number for the top chunks")    
    
    if len(expected_chunks) == 0:
        return 0.0

    top_k = retrieved_chunks[:k]
    if not top_k:
        return 0.0

    expected_set = set(expected_chunks)
    hits = len(set(top_k) & expected_set) 
    return hits/len(expected_set)

def calculate_reciprocal_rank(expected_chunks: list[int],retrieved_chunks: list[int],k: int) -> float:
    if k<1 :
        raise ValueError("Expecting a positive number for the top chunks")    

    top_k = retrieved_chunks[:k]
    
    expected_set = set(expected_chunks)
    for rank, chunk in enumerate(top_k, start=1):
        if chunk in expected_set:
            return 1/rank
    
    return 0.0

def calculate_mrr(reciprocal_ranks: list[float]) -> float:
    if not reciprocal_ranks:
        return 0.0

    return sum(reciprocal_ranks) / len(reciprocal_ranks)

    