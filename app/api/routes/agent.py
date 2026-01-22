from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.agent import AgentRequest
from app.agents.finance_agent import ask_finance_agent

router = APIRouter(prefix="/agent", tags=["Agent"])

@router.post("/ask")
def ask_agent(payload: AgentRequest, db: Session = Depends(get_db)):
    return ask_finance_agent(db=db, user_id=payload.user_id, question=payload.question)

