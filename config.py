import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
JWT_SECRET = os.getenv("JWT_SECRET", "fallback_secret_change_me")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "spendwise")

# JWT token expiry in seconds (7 days)
JWT_EXPIRY = 7 * 24 * 60 * 60

# Categories
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Rent", "Other"]
