from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.analytics_service import get_summary

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/summary")
def summary(user_id: int, db: Session = Depends(get_db)):
    return get_summary(db, user_id)
