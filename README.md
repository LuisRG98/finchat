# FinChat – Financial Intelligent Agent

## Features
- Financial analytics from PostgreSQL
- Spending alerts
- Intelligent agent with memory
- Vector database (FAISS)
- Local embeddings (sentence-transformers)
- FastAPI backend
- Streamlit UI

## Architecture
- FastAPI
- PostgreSQL
- FAISS
- Sentence Transformers
- Streamlit

## How to run
1. Start PostgreSQL
2. Run FastAPI
   uvicorn app.main:app --reload
3. Run UI
   streamlit run ui/app.py
