# app/vectorstore/ingest.py

from app.vectorstore.embeddings import embed_texts


def ingest_transactions(transactions: list[dict]):
    """
    Inserta transacciones en el vector store
    """
    texts = []

    for tx in transactions:
        text = f"""
        Transaction ID: {tx.external_id}
        Amount: {tx.amount}
        Category: {tx.category}
        Date: {tx.date}
        """
        texts.append(text.strip())

    embeddings = embed_texts(texts)

    for tx, emb in zip(transactions, embeddings):
        # Aquí guardas en tu vector DB (FAISS, PGVector, etc.)
        save_embedding(tx, emb)


def save_embedding(tx, embedding):
    # implementación real aquí
    pass
