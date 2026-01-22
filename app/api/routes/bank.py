from fastapi import APIRouter

router = APIRouter(
    prefix="/bank",
    tags=["Bank"]
)

@router.post("/sync")
def sync_bank():
    return {"status": "ok"}
