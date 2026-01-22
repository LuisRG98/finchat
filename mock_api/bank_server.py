from fastapi import FastAPI

app = FastAPI(title="Mock Bank API")

@app.get("/transactions")
def get_transactions():
    return [
        {
            "id": "tx_001",
            "amount": 120.50,
            "category": "groceries",
            "date": "2025-03-01"
        },
        {
            "id": "tx_002",
            "amount": 75.00,
            "category": "transport",
            "date": "2025-03-02"
        },
        {
            "id": "tx_003",
            "amount": 300.00,
            "category": "rent",
            "date": "2025-03-03"
        }
    ]
