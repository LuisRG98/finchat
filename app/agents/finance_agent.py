from sqlalchemy.orm import Session

from app.services.analytics_service import get_summary
from app.services.alerts_service import detect_alerts
from app.services.transactions_service import get_largest_expense, list_transactions

from app.vectorstore.schema import vector_store
from app.agents.intents import detect_intent

def ask_finance_agent(db: Session, user_id: int, question: str):
    # 1) Datos estructurados del usuario
    summary = get_summary(db, user_id)
    alerts = detect_alerts(db, user_id)

    # 2) Memoria vectorial aislada por usuario
    memory_key = f"user:{user_id} | {question}"
    memory_hits = vector_store.search(memory_key)

    response = []

    # Si hay memoria, lo mencionamos (puedes hacerlo condicional en UI si prefieres)
    if memory_hits:
        response.append("I found similar previous questions and reused context.")

    intent = detect_intent(question)

    # Helpers de datos
    total_spent = summary.get("total_spent", 0)
    total_income = summary.get("total_income", 0)
    balance = summary.get("balance", 0)
    by_category = summary.get("by_category", [])
    by_month = summary.get("by_month", [])

    # 3) Responder según intención
    if intent == "spending_summary":
        response.append(f"Your total spending is ${float(total_spent):.2f}.")
        response.append(f"Your total income is ${float(total_income):.2f}.")
        response.append(f"Your balance is ${float(balance):.2f}.")

    elif intent == "income_summary":
        response.append(f"Your total income is ${float(total_income):.2f}.")

    elif intent == "balance_summary":
        response.append(f"Your balance is ${float(balance):.2f}.")

    elif intent == "top_month":
        if not by_month:
            response.append("I don't have monthly expense data yet. Ensure your expenses have valid dates.")
        else:
            top = max(by_month, key=lambda x: x.get("total", 0))
            response.append(f"The month you spent the most was {top['month']} with ${float(top['total']):.2f}.")

    elif intent == "top_category":
        if not by_category:
            response.append("I don't have category expense data yet.")
        else:
            top = max(by_category, key=lambda x: x.get("total", 0))
            response.append(f"Your biggest expense category is '{top['category']}' with ${float(top['total']):.2f}.")

    elif intent == "largest_expense":
        tx = get_largest_expense(db, user_id)
        if not tx:
            response.append("I couldn't find any expense transactions.")
        else:
            response.append(
                f"Your largest expense was ${tx['amount']:.2f} on {tx['date']} in '{tx['category']}'."
            )

    elif intent == "list_transactions":
        txs = list_transactions(db, user_id, limit=15)
        if not txs:
            response.append("No transactions found.")
        else:
            response.append(f"Here are your latest {len(txs)} transactions:")
            # Mostrar un mini-resumen textual
            for t in txs[:8]:
                response.append(f"- {t['date']} | {t['type']} | {t['category']} | ${t['amount']:.2f}")
            # Devolver también la lista para UI si quieres tabla
            extra_payload = {"transactions": txs}
        # Nota: extra_payload se define solo si hay txs

    elif intent == "alerts":
        if alerts["alerts_count"] == 0:
            response.append("No alerts detected for your current data.")
        else:
            for alert in alerts["alerts"]:
                response.append(alert["message"])

    elif intent == "compare_this_vs_last":
        # Comparación simple usando by_month (YYYY-MM)
        if len(by_month) < 2:
            response.append("I need at least two months of expense data to compare this month vs last month.")
        else:
            # asumimos by_month ordenado ascendente desde el service
            last = by_month[-1]
            prev = by_month[-2]
            diff = float(last["total"]) - float(prev["total"])
            sign = "more" if diff > 0 else "less"
            response.append(
                f"In {last['month']} you spent ${float(last['total']):.2f}, "
                f"which is ${abs(diff):.2f} {sign} than {prev['month']} (${float(prev['total']):.2f})."
            )

    else:
        response.append(
            "I can help with: spending, income, balance, top month/category, largest expense, alerts, "
            "and listing transactions. Try: 'Which month did I spend the most?'"
        )

    # 4) Siempre agrega alertas al final si hay (si no quieres, puedes hacerlo solo cuando pregunten)
    if intent != "alerts" and alerts["alerts_count"] > 0:
        for alert in alerts["alerts"]:
            response.append(alert["message"])

    final_answer = " ".join(response)

    # 5) Guardar memoria vectorial (manteniendo tu funcionalidad)
    vector_store.add(
        memory_key,
        {
            "user_id": user_id,
            "question": question,
            "answer": final_answer,
            "intent": intent,
            "alerts": alerts["alerts_count"],
        }
    )

    # 6) Respuesta final: mantenemos lo que ya devolvías
    result = {
        "user_id": user_id,
        "question": question,
        "intent": intent,
        "answer": final_answer,
        "memory_hits": memory_hits,
        "summary": summary,
        "alerts": alerts,
    }

    # Si el intent devolvió transacciones, las incluimos para UI tabla
    if intent == "list_transactions" and "extra_payload" in locals():
        result.update(extra_payload)

    return result
