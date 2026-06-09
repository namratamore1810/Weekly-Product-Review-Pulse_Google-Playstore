import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists)
load_dotenv()

class Config:
    APP_ID = os.getenv("APP_ID", "com.nextbillion.groww")
    REVIEW_WINDOW_WEEKS = int(os.getenv("REVIEW_WINDOW_WEEKS", "8"))
    PLAY_STORE_LANG = os.getenv("PLAY_STORE_LANG", "en")
    PLAY_STORE_COUNTRY = os.getenv("PLAY_STORE_COUNTRY", "in")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    DELIVERY_SERVER_URL = os.getenv("DELIVERY_SERVER_URL", "https://web-production-932ee.up.railway.app")
    GOOGLE_DOC_ID = os.getenv("GOOGLE_DOC_ID", "YOUR_DOC_ID_HERE")
    STAKEHOLDER_EMAIL = os.getenv("STAKEHOLDER_EMAIL", "stakeholders@example.com")

config = Config()
