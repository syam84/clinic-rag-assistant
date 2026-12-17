import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="clinic_knowledge"
)

question = "Can I drink water before my blood test?"
question = "Is water allowed during fasting?"
question_embedding = model.encode(question).tolist()

result = collection.query(query_embeddings=question_embedding,n_results=3)

for index, document in enumerate(result["documents"][0]):
    print(f"{index + 1}. {document}")
    print(f"Distance: {result['distances'][0][index]:.4f}")