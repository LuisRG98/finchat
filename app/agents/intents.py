import re

def _normalize(text: str) -> str:
    """
    Normalización ligera:
    - lower
    - colapsa espacios
    - corrige typos comunes (gates -> gastes)
    """
    q = text.lower().strip()
    q = re.sub(r"\s+", " ", q)

    # typos comunes ES
    q = q.replace("gates", "gastes")   # tu caso
    q = q.replace("gats", "gastes")
    q = q.replace("gaste ", "gastes ")
    return q

def detect_intent(question: str) -> str:
    q = _normalize(question)

    # helpers
    def any_has(*words) -> bool:
        return any(w in q for w in words)

    # ==========================
    # TOP MONTH (EN + ES)
    # ==========================
    # EN patterns: "which month ... most"
    # ES patterns: "qué mes ... más", "mes que más gasté", "dónde gasté más"
    is_month = any_has("month", "monthly", "mes")
    is_most = any_has("most", "highest", "max", "biggest", "más", "mas", "mayor", "máximo", "maximo")
    is_spend = any_has("spend", "spent", "gasto", "gastar", "gastes", "gasté", "gaste", "gastado", "gastando")

    if is_month and is_most and is_spend:
        return "top_month"

    # ==========================
    # TOP CATEGORY (EN + ES)
    # ==========================
    is_category = any_has("category", "categoría", "categoria")
    if is_category and is_most and is_spend:
        return "top_category"

    # ==========================
    # Largest transaction
    # ==========================
    if any_has("largest", "biggest", "max", "mayor", "más grande", "mas grande") and any_has("transaction", "expense", "transacción", "transaccion", "gasto"):
        return "largest_expense"

    # ==========================
    # Compare months
    # ==========================
    if (("compare" in q or "comparar" in q) and ("this month" in q or "este mes" in q) and ("last month" in q or "mes pasado" in q)):
        return "compare_this_vs_last"

    # ==========================
    # Listing
    # ==========================
    if (any_has("list", "show", "listar", "muestra", "mostrar") and any_has("transactions", "transacciones")):
        return "list_transactions"

    # ==========================
    # Alerts
    # ==========================
    if any_has("alert", "alerts", "warning", "overspend", "problem", "alerta", "alertas", "problema", "exceso"):
        return "alerts"

    # ==========================
    # Summary
    # ==========================
    if is_spend:
        return "spending_summary"

    if any_has("income", "salary", "ingreso", "ingresos", "sueldo"):
        return "income_summary"

    if any_has("balance", "saldo"):
        return "balance_summary"

    return "fallback"
