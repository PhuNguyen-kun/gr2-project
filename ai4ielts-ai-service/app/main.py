"""
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import score, health

app = FastAPI(
    title="AI4IELTS AI Service",
    description="IELTS Writing Scoring Service using AI/NLP",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["health"])
app.include_router(score.router, prefix="/api/v1", tags=["scoring"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "AI4IELTS AI Service",
        "version": "0.1.0",
        "status": "running"
    }
