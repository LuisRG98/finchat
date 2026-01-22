from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models.transaction import Transaction
from app.schemas.transactions import TransactionCreate

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("", status_code=201)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    # external_id opcional: si no lo envían, generamos uno simple
    ext = payload.external_id or f"ui_{payload.user_id}_{payload.type}_{payload.date.isoformat()}_{payload.category}"

    # evitar duplicados si external_id llega repetido
    existing = db.query(Transaction).filter(Transaction.external_id == ext).first()
    if existing:
        raise HTTPException(status_code=409, detail="external_id already exists")

    tx = Transaction(
        user_id=payload.user_id,
        external_id=ext,
        amount=payload.amount,
        category=payload.category.strip(),
        date=payload.date,
        type=payload.type,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    return {
        "id": tx.id,
        "user_id": tx.user_id,
        "external_id": tx.external_id,
        "amount": float(tx.amount),
        "category": tx.category,
        "date": str(tx.date),
        "type": tx.type,
    }
