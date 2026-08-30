import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = Path(os.getenv("KNOWLEDGE_DIR", BASE_DIR / "knowledge"))
UPLOADS_DIR = KNOWLEDGE_DIR / "uploads"
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", BASE_DIR / "chroma_db"))
DB_PATH = Path(os.getenv("DB_PATH", BASE_DIR / "assistant.db"))
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

BOT_TOKEN = os.getenv("BOT_TOKEN")
