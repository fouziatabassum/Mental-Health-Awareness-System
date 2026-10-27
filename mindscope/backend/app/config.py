import os
from dotenv import load_dotenv

load_dotenv()

# Default is SQLite so the project runs with zero external setup.
# Swap to PostgreSQL by setting DATABASE_URL, e.g.:
#   postgresql://user:password@localhost:5432/mindscope
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mindscope.db")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
