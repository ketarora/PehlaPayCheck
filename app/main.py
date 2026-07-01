from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.api.schemas import HealthResponse
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ = app
    yield


app = FastAPI(
    title=settings.app_name,
    description="Deterministic tax engine with grounded RAG explanations for first-time salaried employees in India.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", financial_year=settings.financial_year)
