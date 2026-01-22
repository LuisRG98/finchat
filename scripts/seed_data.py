from datetime import date
from app.db.session import SessionLocal
from app.db.models import User, Transaction

db = SessionLocal()

# 1️⃣ Crear usuario
user = User(
    name="Luis",
    email="luis@email.com"
)

db.add(user)
db.commit()
db.refresh(user)

# 2️⃣ Crear transacciones
transactions = [
    Transaction(
        user_id=user.id,
        external_id="tx_001",
        amount=120.5,
        category="groceries",
        date=date(2025, 3, 1)
    ),
    Transaction(
        user_id=user.id,
        external_id="tx_002",
        amount=75,
        category="transport",
        date=date(2025, 3, 2)
    ),
    Transaction(
        user_id=user.id,
        external_id="tx_003",
        amount=300,
        category="rent",
        date=date(2025, 3, 3)
    ),
]

db.add_all(transactions)
db.commit()
db.close()

print("✅ Datos insertados correctamente")
