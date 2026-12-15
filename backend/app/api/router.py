
from fastapi import APIRouter

from app.api.v1.accounts import router as accounts_router
from app.api.v1.cards import router as cards_router
from app.api.v1.customer import router as customer_router
from app.api.v1.loans import router as loans_router
from app.api.v1.services import router as services_router
from app.api.v1.sessions import router as sessions_router
from app.api.v1.transactions import router as transactions_router

from app.api.v1.chat import router as chat_router

api_router = APIRouter()

api_router.include_router(customer_router)
api_router.include_router(accounts_router)
api_router.include_router(transactions_router)
api_router.include_router(cards_router)
api_router.include_router(loans_router)
api_router.include_router(services_router)

api_router.include_router(sessions_router)
api_router.include_router(chat_router, prefix="/chat", tags=["Chat"])