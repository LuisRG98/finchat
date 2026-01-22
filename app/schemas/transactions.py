from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal
from typing import Literal

class TransactionCreate(BaseModel):
    user_id: int = Field(..., ge=1)
    amount: Decimal = Field(..., gt=0)
    category: str = Field(..., min_length=1, max_length=100)
    date: date
    type: Literal["income", "expense"]
    external_id: str | None = None  # opcional
