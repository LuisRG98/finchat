from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models import Transaction

def get_by_external_id(db: Session, external_id: str):
    return db.query(Transaction).filter(
        Transaction.external_id == external_id
    ).first()

def create_transaction(db: Session, data: dict):
    transaction = Transaction(
        external_id=data["id"],
        amount=float(data["amount"]),
        category=data["category"],
        date=datetime.strptime(data["date"], "%Y-%m-%d").date()
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction
