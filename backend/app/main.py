from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.routes import auth_router, management_router
from app.auth.sessions import initialize_session_database

from app.config import (
    APP_HOST,
    APP_NAME,
    APP_PORT,
    APP_VERSION,
    DATA_DIR,
    FRONTEND_URL,
)

from app.policies.pipeline import setup
from app.qa.routes import router as question_router
from app.policies.withdraw import router as withdraw_router
from app.policies.edits import router as edits_router
from app.policies.sources import router as source_router
from app.policies.results import router as results_router

from app.policies.routes import (
    management_policy_router,
    reader_policy_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    initialize_session_database()

    setup()

    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    lifespan=lifespan,
    description="AI-powered enterprise policy intelligence system.",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Policy-Request"],
)


app.include_router(auth_router)
app.include_router(management_router)
app.include_router(management_policy_router)
app.include_router(reader_policy_router)
app.include_router(results_router)
app.include_router(source_router)
app.include_router(withdraw_router)
app.include_router(edits_router)
app.include_router(question_router)


@app.get("/", tags=["System"])
def root():
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "message": "Welcome to Enterprise Policy Intelligence",
    }


@app.get("/api/health", tags=["System"])
def health_check():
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