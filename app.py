from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

# ---------- CREATE APP ----------
app = Flask(__name__)
CORS(app, supports_credentials=True)

# ---------- REGISTER BLUEPRINTS ----------
from routes.auth import auth_bp
from routes.expenses import expenses_bp
from routes.analytics import analytics_bp
from routes.chat import chat_bp
from routes.predictions import predictions_bp

app.register_blueprint(auth_bp)
app.register_blueprint(expenses_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(predictions_bp)


# ---------- HEALTH CHECK ----------
@app.route("/api/health")
def health():
    return {"status": "ok", "version": "2.0"}


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True, port=5001)