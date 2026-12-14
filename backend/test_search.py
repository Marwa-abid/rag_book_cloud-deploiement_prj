from app.vectorstore import VectorStore
from app.embeddings import EmbeddingService

embedding = EmbeddingService()
store = VectorStore(embedding_service=embedding)

questions = [
    "What is the main subject of this book?",
    "What skills should a software developer develop?",
    "How can a software developer improve their career?"
]

for question in questions:
    print("\n\n====================================")
    print("QUESTION :", question)
    print("====================================")

    query_embedding = embedding.embed_query(question)

    for k in [4, 6, 8]:
        results = store.query(query_embedding, top_k=k)

        print(f"\n--- TOP {k} ---")

        for result in results:
            print(
                "\nPage :", result["metadata"].get("page"),
                "| Score :", round(result["score"], 3)
            )
            print("Passage :", result["text"][:250])