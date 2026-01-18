from app.core.config import settings
from app.llm.gemini import GeminiLLM


def get_llm():
    provider = settings.LLM_PROVIDER.lower()

    if provider == "gemini":
        return GeminiLLM()

    raise ValueError(f"Unsupported LLM provider: {provider}")
