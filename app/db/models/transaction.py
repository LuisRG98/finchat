from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    external_id = Column(String, unique=True)
    amount = Column(Numeric)
    category = Column(String)
    date = Column(Date)
    type = Column(String, nullable=False)
    user = relationship("User", back_populates="transactions")
