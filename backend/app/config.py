import os
from pathlib import Path
from dotenv import load_dotenv


# Define the backend root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the .env file.
load_dotenv(BASE_DIR / ".env")


# Application configuration.
APP_NAME = os.getenv("APP_NAME", "Enterprise Policy Intelligence")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

# Backend server configuration.
APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# Frontend connection configuration.
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# Directory for persistent application data.
DATA_DIR = (BASE_DIR / os.getenv("DATA_DIR", "../data")).resolve()