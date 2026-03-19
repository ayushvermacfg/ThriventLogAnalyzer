import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
SECRETS_DIR = BASE_DIR / ".secrets"
SECRETS_DIR.mkdir(exist_ok=True)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
FERNET_KEY_PATH = SECRETS_DIR / "fernet.key"

# CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

# Server
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
API_PREFIX = "/api"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
