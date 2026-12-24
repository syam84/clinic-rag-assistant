import pytest
from pathlib import Path
from rag.retrieval_evaluator import calculate_precision_at_k,calculate_recall_at_k,calculate_reciprocal_rank,calculate_mrr
from rag.retrieval_evaluation_runner import evaluate_retrieval_question,aggregate_retrieval_metrics,run_retrieval_evaluation

#Tests All Possible Precision Outcomes
def test_precision_at_k_returns_one_when_all_chunks_are_relevant():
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

def test_precision_when_no_relevant_chunks_retrieved():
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

def test_mrr_different_ranking_positions():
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

def test_evaluate_retrieval_question_returns_expected_metrics():
    record = {
        "expected_chunks": [2, 5],
        "sources": [
            {"chunk_index": 7},
            {"chunk_index": 2},
            {"chunk_index": 5}
        ],
        "answerable": True
    }
    result = evaluate_retrieval_question(record,3)

    assert result["precision_at_3"] == pytest.approx(2/3)
    assert result["recall_at_3"] == 1
    assert result["reciprocal_rank"] == 0.5

def test_evaluate_retrieval_question_rejects_unanswerable_question():
    record = {
        "expected_chunks": [],
        "sources": [],
        "answerable": False
    }

    with pytest.raises(ValueError, match="The question is not answerable !!!"):
        evaluate_retrieval_question(record, 3)

def test_aggregation_calculation_function_valid_response():
    question_results = [
        {
            "precision_at_3": 0.33,
            "recall_at_3": 1.0,
            "reciprocal_rank": 1.0
        },
        {
            "precision_at_3": 0.67,
            "recall_at_3": 1.0,
            "reciprocal_rank": 0.5
        },
        {
            "precision_at_3": 0.33,
            "recall_at_3": 0.5,
            "reciprocal_rank": 0.3333
        }
    ]

    result = aggregate_retrieval_metrics(question_results)

    assert result['mean_precision_at_3'] == pytest.approx(0.4433333333333333)
    assert result["mean_recall_at_3"] == pytest.approx(0.8333333333333333)
    assert result["mrr"] == pytest.approx(0.6111)
    assert result["total_questions"] == 3

def test_aggregation_calculation_function_with_empty_result():
    question_results = []

    result = aggregate_retrieval_metrics(question_results)

    assert result['mean_precision_at_3'] == 0
    assert result["mean_recall_at_3"] == 0
    assert result["mrr"] == 0
    assert result["total_questions"] == 0

def test_retrieval_evaluation():
    evaluation_result = run_retrieval_evaluation(Path("rag_evaluation_results.json"),3)

    assert evaluation_result["total_questions"] == 20
