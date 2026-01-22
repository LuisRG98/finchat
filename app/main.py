from fastapi import FastAPI
from app.api.routes.bank import router as bank_router
from app.api.routes.transactions import router as transactions_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.agent import router as agent_router
from app.api.routes.alerts import router as alerts_router

app = FastAPI(title="FinChat API")

app.include_router(bank_router)
app.include_router(analytics_router)
app.include_router(transactions_router)
app.include_router(agent_router)
app.include_router(alerts_router)

