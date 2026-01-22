from sqlalchemy.orm import Session
from decimal import Decimal
from sqlalchemy import func
from app.db.models.transaction import Transaction

MONTHLY_LIMIT = 400  # ajusta a tu demo

def detect_alerts(db: Session, user_id: int):
    alerts = []

    total = (
        db.query(func.sum(Transaction.amount))
        .filter(Transaction.user_id == user_id, Transaction.type == "expense")
        .scalar()
    ) or 0

    if total > MONTHLY_LIMIT:
        alerts.append({
            "type": "HIGH_TOTAL_SPENDING",
            "message": f"Total spending {float(total)} exceeds limit {MONTHLY_LIMIT}"
        })

    rows = (
        db.query(Transaction.category, func.sum(Transaction.amount))
        .filter(Transaction.user_id == user_id, Transaction.type == "expense")
        .group_by(Transaction.category)
        .all()
    )

    for category, amount in rows:
        if total and amount > total * Decimal("0.6"):
            alerts.append({
                "type": "CATEGORY_DOMINANCE",
                "message": f"Category '{category}' represents more than 60% of total spending"
            })

    big_tx = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id, Transaction.type == "expense")
        .order_by(Transaction.amount.desc())
        .first()
    )

    if big_tx and float(big_tx.amount) > 250:
        alerts.append({
            "type": "LARGE_TRANSACTION",
            "message": f"Large expense detected: {float(big_tx.amount)} in {big_tx.category}"
        })

    return {"alerts_count": len(alerts), "alerts": alerts}
