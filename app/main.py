"""
main.py — FastAPI entry point.
Registers all routes and starts the application.
"""

from fastapi import FastAPI
from app.api.routes import router
from app.utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="NIAT AI Bootcamp — Voice Calling System",
    description="AI-powered outbound calling system to drive NIAT AI Bootcamp registrations.",
    version="1.0.0",
)

app.include_router(router, prefix="/api")


@app.get("/")
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "bootcamp-registration-voice-ai"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
