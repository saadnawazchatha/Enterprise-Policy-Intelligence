import os
from pathlib import Path
from dotenv import load_dotenv


# Define the backend root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment configuration.
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


# Application configuration.
APP_NAME = os.getenv("APP_NAME", "Enterprise Policy Intelligence")
APP_VERSION = os.getenv("APP_VERSION", "0.3.0")

# Backend server configuration.
APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# Frontend configuration.
FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173",
).rstrip("/")

# Persistent application storage.
DATA_DIR = (BASE_DIR / os.getenv("DATA_DIR", "../data")).resolve()

# Authentication database location.
AUTH_DB_PATH = DATA_DIR / "auth.sqlite3"

# Policy catalog database location.
POLICY_DB_PATH = DATA_DIR / "policy_catalog.sqlite3"

# Persistent storage for original policy documents.
POLICY_FILES_DIR = DATA_DIR / "policies"

# Manager account configuration.
MANAGER_USERNAME = os.getenv("MANAGER_USERNAME", "admin")
MANAGER_PASSWORD_HASH = os.getenv("MANAGER_PASSWORD_HASH", "")

# Session configuration.
SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "epi_session")

SESSION_DURATION_HOURS = int(
    os.getenv("SESSION_DURATION_HOURS", "8")
)

if SESSION_DURATION_HOURS <= 0:
    raise ValueError("Session duration must be greater than zero.")

SESSION_DURATION_SECONDS = SESSION_DURATION_HOURS * 60 * 60

# Secure cookies must be enabled when deploying over HTTPS.
SESSION_COOKIE_SECURE = (
    os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
)