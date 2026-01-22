from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models.transaction import Transaction

def get_largest_expense(db: Session, user_id: int):
    tx = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id, Transaction.type == "expense")
        .order_by(Transaction.amount.desc())
        .first()
    )
    if not tx:
        return None
    return {
        "id": tx.id,
        "amount": float(tx.amount),
        "category": tx.category,
        "date": str(tx.date),
        "external_id": tx.external_id,
    }

def list_transactions(db: Session, user_id: int, limit: int = 20):
    rows = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "amount": float(r.amount),
            "type": r.type,
            "category": r.category,
            "date": str(r.date),
        } for r in rows
    ]
