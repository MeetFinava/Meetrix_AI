import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq
from langchain_groq import ChatGroq

load_dotenv()

DEFAULT_MODEL = "openai/gpt-oss-120b"


def get_model_name() -> str:
    return os.getenv("OPEN_SOURCE_CHAT_MODEL") or DEFAULT_MODEL


def _require_key() -> str:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set. Run 'python setup_keys.py' in the backend folder.")
    return key


@lru_cache(maxsize=1)
def get_groq_client() -> Groq:
    # The free tier has a low tokens-per-minute cap, so let the SDK wait and retry on 429.
    return Groq(api_key=_require_key(), max_retries=6)


def completion_options(model: str) -> dict:
    # gpt-oss models reason before answering; "low" keeps token use inside free-tier limits.
    return {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    return ChatGroq(model=get_model_name(), groq_api_key=_require_key(), temperature=0.7, max_retries=6)
