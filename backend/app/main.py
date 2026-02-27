import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import get_settings
from app.logger import setup_logger
from app.routes.audit import router as audit_router
from app.services.compliance_rag import get_chroma_collection

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    setup_logger()
    os.makedirs("logs", exist_ok=True)
    
    logger.info("🚀 Loan Agreement Intelligence Platform starting...")
    logger.info(f"Debug mode: {settings.debug_mode}")
    logger.info(f"Groq model: {settings.groq_model}")
    
    # Pre-initialize ChromaDB and embeddings
    try:
        logger.info("Initializing ChromaDB and seeding RBI guidelines...")
        get_chroma_collection()
        logger.info("✅ ChromaDB ready")
    except Exception as e:
        logger.error(f"ChromaDB init failed: {e}")
    
    yield
    
    logger.info("Shutting down...")


app = FastAPI(
    title="Loan Agreement Intelligence Platform",
    description="AI-powered Indian loan, credit card & NBFC agreement audit system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(audit_router)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model": settings.groq_model,
        "debug": settings.debug_mode
    }
