from app.vectorstore.chroma import collection
from app.vectorstore.embeddings import embed_text

def search_similar_transactions(query: str, top_k: int = 5):
    embedding = embed_text(query)

    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k
    )

    return results["documents"][0]
