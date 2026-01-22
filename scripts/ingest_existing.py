# scripts/ingest_existing.py

from app.vectorstore.ingest import ingest_transactions
from app.db.session import SessionLocal
from app.db.models import Transaction  # ejemplo


def get_transactions():
    db = SessionLocal()
    try:
        return db.query(Transaction).all()
    finally:
        db.close()


if __name__ == "__main__":
    transactions = get_transactions()
    ingest_transactions(transactions)
