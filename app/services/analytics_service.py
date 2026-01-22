from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models.transaction import Transaction

def get_category_summary(db: Session, user_id: int):
    """
    Suma SOLO gastos por categoría para el gráfico de categorías.
    """
    results = (
        db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total")
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
        )
        .group_by(Transaction.category)
        .all()
    )

    return [{"category": c, "total": float(t)} for c, t in results]


def get_monthly_expenses(db: Session, user_id: int):
    month_expr = func.to_char(Transaction.date, "YYYY-MM")

    results = (
        db.query(
            month_expr.label("month"),
            func.sum(Transaction.amount).label("total"),
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date.isnot(None),
        )
        .group_by(month_expr)
        .order_by(month_expr)
        .all()
    )

    return [{"month": m, "total": float(t)} for m, t in results]


def get_summary(db: Session, user_id: int):
    """
    Resumen para dashboard:
    - total_spent (expense)
    - total_income (income)
    - balance = income - expense
    - by_category (expense)
    - by_month (expense)
    """
    total_spent = (
        db.query(func.sum(Transaction.amount))
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
        )
        .scalar()
    ) or 0

    total_income = (
        db.query(func.sum(Transaction.amount))
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "income",
        )
        .scalar()
    ) or 0

    by_category = get_category_summary(db, user_id)
    by_month = get_monthly_expenses(db, user_id)

    return {
        "user_id": user_id,
        "total_spent": float(total_spent),
        "total_income": float(total_income),
        "balance": float(total_income - total_spent),
        "by_category": by_category,
        "by_month": by_month,
    }
