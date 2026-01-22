from sqlalchemy.orm import Session
from app.services.analytics_service import get_summary
from app.services.transactions_service import get_largest_expense, list_transactions
from app.services.alerts_service import detect_alerts

def respond(intent_name: str, db: Session, user_id: int, question: str, intent_data: dict) -> dict:
    summary = get_summary(db, user_id)

    if intent_name == "spending_summary":
        return {"answer": f"Your total spending is ${summary['total_spent']:.2f}."}

    if intent_name == "income_summary":
        return {"answer": f"Your total income is ${summary['total_income']:.2f} and your balance is ${summary['balance']:.2f}."}

    if intent_name == "top_month":
        by_month = summary.get("by_month", [])
        if not by_month:
            return {"answer": "I don't have monthly expense data yet. Make sure your expenses have valid dates."}
        top = max(by_month, key=lambda x: x.get("total", 0))
        return {"answer": f"You spent the most in {top['month']}: ${top['total']:.2f}."}

    if intent_name == "top_category":
        by_cat = summary.get("by_category", [])
        if not by_cat:
            return {"answer": "No category data available yet."}
        top = max(by_cat, key=lambda x: x.get("total", 0))
        return {"answer": f"Your biggest expense category is '{top['category']}' with ${top['total']:.2f}."}

    if intent_name == "largest_transaction":
        tx = get_largest_expense(db, user_id)
        if not tx:
            return {"answer": "I couldn't find any expense transactions."}
        return {"answer": f"Your largest expense was ${tx['amount']:.2f} on {tx['date']} in category '{tx['category']}'."}

    if intent_name == "alerts":
        alerts = detect_alerts(db, user_id)
        if alerts["alerts_count"] == 0:
            return {"answer": "No alerts detected."}
        msgs = " ".join(a["message"] for a in alerts["alerts"])
        return {"answer": msgs}

    if intent_name == "list_transactions":
        month = intent_data.get("month")
        rows = list_transactions(db, user_id, month=month, limit=20)
        if not rows:
            return {"answer": "No transactions found for that filter.", "transactions": []}
        return {"answer": f"Here are the latest {len(rows)} transactions.", "transactions": rows}

    return {
        "answer": (
            "I can answer questions about spending, income, balance, top month/category, largest expense, alerts, "
            "and listing transactions. Try: 'Which month did I spend the most?'"
        )
    }
