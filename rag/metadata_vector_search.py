import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="clinic_knowledge_metadata"
)

question = "Can I drink water before my blood test?"
question_embedding = model.encode(question).tolist()

results = collection.query(
    query_embeddings=[question_embedding],
    n_results=5,
    where={
        "$and": [
                {"clinic_id": 101},
                {"category": "blood_test"}
            ]
        }
)

for index, document in enumerate(results["documents"][0]):
    print(f"{index + 1}. {document}")
    print(f"Distance: {results['distances'][0][index]:.4f}")