from contextlib import asynccontextmanager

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

from app.auth.sessions import initialize_session_database

from app.auth.routes import (
    auth_router,
    management_router,
)

from app.policies.database import (
    initialize_policy_database,
)

from app.policies.routes import (
    management_policy_router,
    reader_policy_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize application resources during startup."""

    # Create persistent application storage.
    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Initialize the authentication session database.
    initialize_session_database()

    # Initialize the policy catalog and document storage.
    initialize_policy_database()

    yield


# Initialize the FastAPI application.
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered enterprise policy intelligence system.",
    lifespan=lifespan,
)


# Configure frontend-backend communication.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Policy-Request"],
)


# Register authentication routers.
app.include_router(auth_router)
app.include_router(management_router)


# Register policy management and reader routers.
app.include_router(management_policy_router)
app.include_router(reader_policy_router)


@app.get("/", tags=["System"])
def root():
    """Return basic application information."""

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "message": "Welcome to Enterprise Policy Intelligence",
    }


@app.get("/api/health", tags=["System"])
def health_check():
    """Report backend availability."""

    return {
        "status": "healthy",
        "service": APP_NAME,
        "version": APP_VERSION,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=APP_HOST,
        port=APP_PORT,
        reload=True,
    )