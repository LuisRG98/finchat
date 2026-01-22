import streamlit as st
import requests
import pandas as pd
from datetime import date

API_URL = "http://localhost:8000"

st.set_page_config(page_title="FinChat Dashboard", layout="wide")
st.title("📊 FinChat Dashboard")

# -----------------------------
# Helpers
# -----------------------------
def get_analytics_summary(user_id: int) -> dict:
    r = requests.get(f"{API_URL}/analytics/summary", params={"user_id": user_id}, timeout=15)
    r.raise_for_status()
    return r.json()

def ask_agent(user_id: int, question: str) -> dict:
    r = requests.post(
        f"{API_URL}/agent/ask",
        json={"user_id": int(user_id), "question": question},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()

def create_transaction(payload: dict) -> dict:
    r = requests.post(f"{API_URL}/transactions", json=payload, timeout=20)
    r.raise_for_status()
    return r.json()

# -----------------------------
# User selector (global)
# -----------------------------
user_id = st.number_input("User ID", min_value=1, value=1, step=1)

# =========================================================
# 1) CHAT (ARRIBA)
# =========================================================
st.subheader("🤖 Chat with Finance Agent")

if "chat" not in st.session_state:
    st.session_state.chat = []

b1, b2 = st.columns([1, 3])
with b1:
    if st.button("🧹 Clear chat"):
        st.session_state.chat = []
        st.rerun()
with b2:
    st.caption("Ask about spending, income, balance, top month/category, alerts, etc.")

for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Type your question…")

if question:
    st.session_state.chat.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    try:
        with st.spinner("Agent is thinking..."):
            result = ask_agent(int(user_id), question)

        answer = result.get("answer", "(No answer returned)")
        st.session_state.chat.append({"role": "assistant", "content": answer})

        with st.chat_message("assistant"):
            st.markdown(answer)

        with st.expander("🔎 Debug (agent output)"):
            st.json(result)

    except requests.RequestException as e:
        st.error(f"❌ Error calling agent: {e}")

st.divider()

# =========================================================
# 2) FORM: AÑADIR INGRESO / GASTO (ARRIBA)
# =========================================================
st.subheader("➕ Add a transaction")

with st.form("add_tx", clear_on_submit=True):
    colA, colB, colC, colD = st.columns(4)

    with colA:
        tx_type = st.selectbox("Type", ["expense", "income"])
    with colB:
        amount = st.number_input("Amount", min_value=0.01, value=10.00, step=1.00, format="%.2f")
    with colC:
        category = st.text_input("Category", value="groceries" if tx_type == "expense" else "salary")
    with colD:
        tx_date = st.date_input("Date", value=date.today())

    external_id = st.text_input("External ID (optional)", value="")

    submitted = st.form_submit_button("Save transaction")

    if submitted:
        payload = {
            "user_id": int(user_id),
            "type": tx_type,
            "amount": amount,              # backend lo recibe como Decimal via Pydantic
            "category": category.strip(),
            "date": tx_date.isoformat(),
        }
        if external_id.strip():
            payload["external_id"] = external_id.strip()

        try:
            created = create_transaction(payload)
            st.success(f"✅ Transaction created (id={created['id']})")
            # refrescar métricas + gráficos
            st.rerun()
        except requests.HTTPError as e:
            # si el backend devolvió error con detail
            try:
                st.error(f"❌ {e.response.json()}")
            except Exception:
                st.error(f"❌ Error creating transaction: {e}")
        except requests.RequestException as e:
            st.error(f"❌ Error creating transaction: {e}")

st.divider()

# =========================================================
# 3) ANALYTICS (MÉTRICAS + GRÁFICOS) - ORIGINAL
# =========================================================
try:
    data = get_analytics_summary(int(user_id))
except requests.RequestException as e:
    st.error(f"❌ Could not load analytics summary: {e}")
    st.stop()

# Métricas
c1, c2, c3 = st.columns(3)
c1.metric("💸 Total spent", f"${data.get('total_spent', 0):,.2f}")
c2.metric("💰 Total income", f"${data.get('total_income', 0):,.2f}")
c3.metric("📈 Balance", f"${data.get('balance', 0):,.2f}")

st.divider()

# Gráfico por categoría
st.subheader("🧾 Expenses by category")
by_category = data.get("by_category", [])
if by_category:
    df_cat = pd.DataFrame(by_category)  # expected: category, total
    if "total" not in df_cat.columns and "amount" in df_cat.columns:
        df_cat = df_cat.rename(columns={"amount": "total"})
    st.bar_chart(df_cat.set_index("category"))
else:
    st.info("No expense data to show by category for this user.")

st.divider()

# Serie mensual
st.subheader("📅 Monthly expenses")
by_month = data.get("by_month", [])
if by_month:
    df_month = pd.DataFrame(by_month)  # expected: month, total
    if "total" not in df_month.columns and "amount" in df_month.columns:
        df_month = df_month.rename(columns={"amount": "total"})
    st.line_chart(df_month.set_index("month"))
else:
    st.info("No monthly expense data to show for this user.")
