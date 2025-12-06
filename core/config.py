import os
from pathlib import Path

# Base directory (project root)
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directory for database
DATA_DIR = BASE_DIR / "data"

# Path to the SQLite database file
DB_PATH = DATA_DIR / "vault.db"
