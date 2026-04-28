from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

_client = MongoClient(MONGO_URI)
db = _client[DB_NAME]

# Collections
users_col = db["users"]
expenses_col = db["expenses"]
chat_col = db["chat_history"]
budgets_col = db["budgets"]

# Indexes
users_col.create_index("email", unique=True)
expenses_col.create_index([("user_id", 1), ("date", -1)])
expenses_col.create_index([("user_id", 1), ("deleted", 1)])
chat_col.create_index([("user_id", 1), ("created_at", -1)])
