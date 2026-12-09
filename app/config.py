import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost").strip(),
    "user": os.getenv("DB_USER", "root").strip(),
    "password": os.getenv("DB_PASSWORD", "").strip(),
    "database": os.getenv("DB_NAME", "hackathon_workspace").strip(),
    "autocommit": True,
}

APP_TITLE = "Hackathon Workspace"
APP_THEME = {
    "bg": "#07111f",
    "sidebar": "#182534",
    "card": "#233445",
    "accent": "#3b82f6",
    "text": "#f8fafc",
    "muted": "#94a3b8",
    "danger": "#ef4444",
    "success": "#22c55e",
    "warning": "#f59e0b",
}
