
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router

app = FastAPI(
    title="BankFlow API",
    description="Multi-Agent Banking Assistant API",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")



# Frontend development URL
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://bankflow-frontend-e3cc.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    return {
        "success": True,
        "message": "Welcome to BankFlow API",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "application": "BankFlow",
        "environment": "development",
    }
