import os
from dotenv import load_dotenv

load_dotenv()


def _f(name, default):
    try:
        return float(os.getenv(name, default))
    except ValueError:
        return float(default)


DB_BACKEND = os.getenv("DB_BACKEND", "mysql").lower()
MYSQL = dict(
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    user=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    database=os.getenv("MYSQL_DATABASE", "support_copilot"),
)
SQLITE_PATH = os.getenv("SQLITE_PATH", "support_copilot.db")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "offline").lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:latest")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

MIN_CONFIDENCE = _f("MIN_CONFIDENCE", 0.20)
TOP_K = int(_f("TOP_K", 3))
EXCEL_PATH = os.getenv("EXCEL_PATH", os.path.join("data", "Support_Knowledge_Base.xlsx"))
