import pytest
from rag.retrieval_evaluator import calculate_precision_at_k,calculate_recall_at_k,calculate_reciprocal_rank,calculate_mrr

#Tests All Possible Precision Outcomes
def test_precision_at_k_returns_one_when_all_chunks_are_relevent():
    expected_chunks = [2, 4]
    retrieved_chunks = [2, 4]
    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,2)

    assert precision == 1

def test_precision_at_k_returns_half_when_half_chunks_are_relevant():
    expected_chunks = [2, 4]
    retrieved_chunks = [2, 7, 4, 9]

    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,2)
    
    assert precision == 0.5
def test_precision_when_no_chunks_retrieved():
    expected_chunks = [2,4]
    retrieved_chunks = []

    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,2)

    assert precision == 0.0

def test_precision_when_no_relevent_chunnks_retrieved():
    expected_chunks = [2,4]
    retrieved_chunks = [7,8,9]

    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,2)

    assert precision == 0.0

def test_precision_when_k_is_invalid():
    expected_chunks = [2,4]
    retrieved_chunks = []

    with pytest.raises(ValueError , match="Expecting a positive number for the top chunks"):
        calculate_precision_at_k(expected_chunks,retrieved_chunks,0)

def test_precision_when_k_is_greater_than_retrieved_chunks():
    expected_chunks = [2,4]
    retrieved_chunks = [2,5,7]

    precision = calculate_precision_at_k(expected_chunks,retrieved_chunks,5)

    assert precision == pytest.approx(1 / 3)

#Testing All Recall Posibilities
def test_recall_when_all_expected_chunks_are_retrieved():
    expected_chunks = [2,4]
    retrieved_chunks = [2,4]

    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,2)

    assert recall == 1
def test_recall_when_partial_expected_chunks_are_retrieved():
    expected_chunks = [2,4,6]
    retrieved_chunks = [2,4]

    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,3)

    assert recall == pytest.approx(2/3)

def test_recall_when_no_expected_chunks_are_retrieved():
    expected_chunks = [2,4]
    retrieved_chunks = [7,8,9]

    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,3)

    assert recall == 0

def test_recall_when_no_expected_chunks():
    expected_chunks = []
    retrieved_chunks = [7,8,9]

    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,3)

    assert recall == 0

def test_recall_when_k_is_zero():
    expected_chunks = [2,4]
    retrieved_chunks = [2,4]

    with pytest.raises(ValueError,match="Expecting a positive number for the top chunks"):
        calculate_recall_at_k(expected_chunks,retrieved_chunks,0)

def test_recall_when_k_is_greater_than_retrieved_chunks():
    expected_chunks = [2,4,6]
    retrieved_chunks = [2,4]

    recall = calculate_recall_at_k(expected_chunks,retrieved_chunks,5)

    assert recall == pytest.approx(2/3)

#Reciprocal Rank Calculation Tests

def test_reciprocal_rank_when_expected_chunk_at_first_position():
    expected_chunks = [2,4]
    retrieved_chunks = [2,4,5,7]

    rec_rank = calculate_reciprocal_rank(expected_chunks,retrieved_chunks,4)

    assert rec_rank == 1

def test_reciprocal_rank_when_expected_chunk_at_second_position():
    expected_chunks = [2,4]
    retrieved_chunks = [5,2,7]

    rec_rank = calculate_reciprocal_rank(expected_chunks,retrieved_chunks,3)

    assert rec_rank == 0.5

def test_reciprocal_rank_when_expected_chunk_at_third_position():
    expected_chunks = [2,4]
    retrieved_chunks = [5,6,4]

    rec_rank = calculate_reciprocal_rank(expected_chunks,retrieved_chunks,3)

    assert rec_rank == pytest.approx(1/3)

def test_reciprocal_rank_when_no_expected_chunk_in_retrieved_chunks():
    expected_chunks = [2,4]
    retrieved_chunks = [7,8,9,5]

    rec_rank = calculate_reciprocal_rank(expected_chunks,retrieved_chunks,4)

    assert rec_rank == 0.0

def test_reciprocal_rank_when_k_is_invalid():
    expected_chunks = [2,4]
    retrieved_chunks = [2,8,9,5]

    with pytest.raises(ValueError,match="Expecting a positive number for the top chunks"):
        calculate_reciprocal_rank(expected_chunks,retrieved_chunks,0)

#MRR Calculation Test
def test_mrr_all_question_rank_first():
    score_list = [1.0,1.0,1.0,1.0]
    mrr_score = calculate_mrr(score_list)

    assert mrr_score == 1

def test_mrr_different_ranking_postions():
    score_list = [1.0,0.5,0.75,0.25]
    mrr_score = calculate_mrr(score_list)

    assert mrr_score == pytest.approx(0.625)

def test_mrr_one_rank_failure():
    score_list = [1.0,0.5,0.75,0.25,0]
    mrr_score = calculate_mrr(score_list)

    assert mrr_score == pytest.approx(0.5)

def test_mrr_with_missing_ranks():
    score_list = []
    mrr_score = calculate_mrr(score_list)

    assert mrr_score == 0.0