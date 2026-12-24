from rag.retrieval_evaluation_runner import load_evaluation_results
from pathlib import Path

file = load_evaluation_results(Path('rag_evaluation_results.json'))

print(file)
