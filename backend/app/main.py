from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import (
    APP_NAME,
    APP_VERSION,
    APP_HOST,
    APP_PORT,
    FRONTEND_URL,
    DATA_DIR,
)


# Create the persistent data directory if it does not exist.
DATA_DIR.mkdir(parents=True, exist_ok=True)


# Initialize the FastAPI application.
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered enterprise policy intelligence system.",
)


# Allow communication between the frontend and backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint providing basic application information.
@app.get("/", tags=["System"])
def root():
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "message": "Welcome to Enterprise Policy Intelligence",
    }


# Health-check endpoint for monitoring backend availability.
@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": APP_NAME,
        "version": APP_VERSION,
    }


# Start the backend using the configured host and port.
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=APP_HOST,
        port=APP_PORT,
        reload=True,
    )