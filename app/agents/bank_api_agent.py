import requests
from app.db.repositories.transaction_repository import (
    get_by_external_id,
    create_transaction
)

BANK_API_URL = "http://localhost:8001"

def sync_bank_data(db):
    response = requests.get(f"{BANK_API_URL}/transactions", timeout=5)
    response.raise_for_status()

    transactions = response.json()
    inserted = 0

    for tx in transactions:
        try:
            exists = get_by_external_id(db, tx["id"])
            if not exists:
                create_transaction(db, tx)
                inserted += 1
        except Exception as e:
            print("❌ Error processing transaction:", tx)
            raise e

    return {
        "total_received": len(transactions),
        "inserted": inserted
    }
