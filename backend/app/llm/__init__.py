"""LLM factory."""

from app.config import get_settings
from app.llm.base import BaseLLM
from app.llm.gemini import GeminiLLM
from app.llm.mock import MockLLM


def get_llm() -> BaseLLM:
    """Return configured LLM provider instance, falling back safely if API key is unset."""
    settings = get_settings()
    if settings.llm_provider == "mock" or not settings.llm_api_key:
        return MockLLM()
    return GeminiLLM()
