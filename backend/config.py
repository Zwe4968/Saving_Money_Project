import os
from dotenv import load_dotenv

# Load environmental variables
load_dotenv()

DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite").lower()
DATABASE_SQLITE_FILE = os.getenv("DATABASE_SQLITE_FILE", "finvue.db")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "finvue_db")

JWT_SECRET = os.getenv("JWT_SECRET", "9a4c8a2b5e3f1c0d7b9a5c8e2b5f1a3d5c8e2b5f1a3d5c8e2b5f1a3d5c8e2b5f")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
