from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def generate_embeddings(texts: list[str]) -> np.ndarray:
    return model.encode(texts)

def generate_query_embedding(question: str) -> np.ndarray:
    return model.encode(question)
