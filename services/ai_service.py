from google import genai
from config import GEMINI_API_KEY

_client = genai.Client(api_key=GEMINI_API_KEY)
MODEL = "gemini-2.0-flash"


def ask_ai(prompt):
    """Get AI response using Gemini 2.0 Flash."""
    try:
        response = _client.models.generate_content(model=MODEL, contents=prompt)
        if response and response.text:
            return response.text.strip()
        return None
    except Exception as e:
        print("AI ERROR:", e)
        return None


def classify_expense(text):
    """Classify expense into a category using AI, with keyword fallback."""
    try:
        prompt = f"""Classify this expense into exactly ONE category from this list:
Food, Travel, Shopping, Bills, Entertainment, Health, Rent, Other

Expense text: {text}

Return ONLY the single category name, nothing else."""

        response = _client.models.generate_content(model=MODEL, contents=prompt)

        if response and response.text:
            raw = response.text.strip().lower()
            mapping = {
                "food": "Food", "travel": "Travel", "shop": "Shopping",
                "bill": "Bills", "entertain": "Entertainment",
                "health": "Health", "rent": "Rent",
            }
            for key, val in mapping.items():
                if key in raw:
                    return val
            return "Other"
    except Exception as e:
        print("AI CATEGORY ERROR:", e)

    # Keyword fallback
    lower = text.lower()
    keywords = {
        "Food": ["food", "pizza", "burger", "lunch", "dinner", "breakfast", "restaurant", "meal", "coffee", "tea", "snack"],
        "Travel": ["uber", "cab", "taxi", "travel", "flight", "train", "bus", "metro", "fuel", "petrol"],
        "Shopping": ["amazon", "shopping", "buy", "purchase", "flipkart", "myntra", "clothes"],
        "Bills": ["bill", "electricity", "water", "gas", "internet", "wifi", "phone", "recharge", "mobile"],
        "Entertainment": ["movie", "netflix", "spotify", "game", "concert", "party"],
        "Health": ["doctor", "medicine", "hospital", "gym", "pharmacy", "health"],
        "Rent": ["rent", "emi", "loan", "mortgage"],
    }
    for cat, words in keywords.items():
        if any(w in lower for w in words):
            return cat
    return "Other"


def get_financial_insight(spending_data, total, top_category, percent):
    """Get AI-powered financial insight."""
    prompt = f"""You are SpendWise AI, a personal finance assistant.

User's spending by category: {spending_data}
Total spending: ₹{total}
Top category: {top_category} ({percent}%)

Give exactly 3 short, actionable financial tips. Format as bullet points.
Keep total response under 100 words. Use ₹ symbol for amounts."""

    result = ask_ai(prompt)
    if result:
        return result
    return f"• {top_category} accounts for {percent}% of your spending. Consider setting a weekly budget.\n• Track daily expenses to identify unnecessary spending.\n• Try the 50/30/20 rule: 50% needs, 30% wants, 20% savings."


def get_chat_response(user_message, spending_data, chat_history_text, monthly_data=None, last_month_data=None):
    """Context-aware chat response with conversation memory."""
    context_parts = [f"Category spending: {spending_data}"]

    if monthly_data:
        context_parts.append(f"This month: ₹{monthly_data}")
    if last_month_data:
        context_parts.append(f"Last month: ₹{last_month_data}")

    prompt = f"""You are SpendWise AI, a personal finance assistant.
You help users understand and improve their spending habits.

USER'S FINANCIAL CONTEXT:
{chr(10).join(context_parts)}

RECENT CONVERSATION:
{chat_history_text}

USER'S NEW MESSAGE: {user_message}

RULES:
- Keep response under 80 words
- Use ₹ currency format with actual numbers from the data
- Be specific — reference actual categories and amounts
- If asked to compare months, provide exact figures and % change
- If asked about savings, calculate 20% of top category
- Be friendly and encouraging
- Never say "I don't have data" — use the context provided

RESPONSE:"""

    result = ask_ai(prompt)
    if result:
        return result

    # Structured fallback
    if not spending_data or spending_data == "{}":
        return "No spending data yet. Add some expenses to get started! 📊"

    return f"Based on your data, you spend most on the top categories. Try asking specific questions like 'how much on food?' or 'compare this vs last month'."
