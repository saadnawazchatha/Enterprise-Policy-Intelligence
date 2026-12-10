from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
)

from pydantic import BaseModel, Field

from app.config import (
    APP_HOST,
    APP_PORT,
    FRONTEND_URL,
    MANAGER_USERNAME,
    MANAGER_PASSWORD_HASH,
    SESSION_COOKIE_NAME,
    SESSION_DURATION_SECONDS,
    SESSION_COOKIE_SECURE,
)

from app.auth.security import authenticate_manager

from app.auth.sessions import (
    create_session,
    validate_session,
    delete_session,
)


# Authentication and management API routers.
auth_router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)

management_router = APIRouter(
    prefix="/api/management",
    tags=["Management"],
)


class LoginRequest(BaseModel):
    """Expected login request structure."""

    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


def verify_request_origin(request: Request):
    """Protect state-changing authentication requests."""

    allowed_origins = {
        FRONTEND_URL,
        f"http://{APP_HOST}:{APP_PORT}",
        f"http://localhost:{APP_PORT}",
    }

    origin = request.headers.get("origin")

    if origin and origin not in allowed_origins:
        raise HTTPException(
            status_code=403,
            detail="Request origin is not allowed.",
        )

    # A custom header prevents ordinary cross-site HTML forms
    # from triggering login or logout requests.
    if request.headers.get("X-Policy-Request") != "1":
        raise HTTPException(
            status_code=403,
            detail="Invalid request header.",
        )


def require_manager(request: Request) -> str:
    """Protect routes that require manager authentication."""

    token = request.cookies.get(SESSION_COOKIE_NAME)

    username = validate_session(token)

    if username is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
        )

    return username


@auth_router.post("/login")
def login(
    credentials: LoginRequest,
    request: Request,
    response: Response,
    _origin: None = Depends(verify_request_origin),
):
    """Authenticate the manager and create a server session."""

    if not MANAGER_PASSWORD_HASH:
        raise HTTPException(
            status_code=503,
            detail="Manager account has not been configured.",
        )

    if not authenticate_manager(
        credentials.username,
        credentials.password,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password.",
        )

    previous_token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    session_token = create_session(previous_token)

    # Store the session token in an HTTP-only browser cookie.
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_token,
        max_age=SESSION_DURATION_SECONDS,
        httponly=True,
        secure=SESSION_COOKIE_SECURE,
        samesite="strict",
        path="/api",
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "authenticated": True,
        "username": MANAGER_USERNAME,
        "message": "Login successful.",
    }


@auth_router.get("/session")
def session_status(
    response: Response,
    username: str = Depends(require_manager),
):
    """Return information about the current manager session."""

    response.headers["Cache-Control"] = "no-store"

    return {
        "authenticated": True,
        "username": username,
    }


@auth_router.post("/logout")
def logout(
    request: Request,
    response: Response,
    _origin: None = Depends(verify_request_origin),
):
    """Invalidate the server session and remove the cookie."""

    token = request.cookies.get(SESSION_COOKIE_NAME)

    delete_session(token)

    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/api",
        httponly=True,
        secure=SESSION_COOKIE_SECURE,
        samesite="strict",
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "authenticated": False,
        "message": "Logout successful.",
    }


@management_router.get("/status")
def management_status(
    response: Response,
    username: str = Depends(require_manager),
):
    """Demonstrate protected management API access."""

    response.headers["Cache-Control"] = "no-store"

    return {
        "authorized": True,
        "username": username,
        "message": "Management access granted.",
    }