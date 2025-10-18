from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import upload
import os

app = FastAPI(
    title="Document Analyzer API",
    description="AI-powered document analysis using OpenAI GPT",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, tags=["Document Analysis"])


@app.on_event("startup")
async def startup_event():
    from .database import engine, Base
    Base.metadata.create_all(bind=engine)


@app.get("/")
async def root():
    return {
        "message": "Document Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload": "POST /upload - Upload and analyze documents"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
