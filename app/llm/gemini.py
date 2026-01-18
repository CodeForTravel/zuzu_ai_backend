from google import genai
from app.llm.base import BaseLLM
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class GeminiLLM(BaseLLM):
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_MODEL

    async def chat(self, messages: list[dict]) -> str:
        contents = [
            {"role": "user" if m["role"] in ("user", "system") else "model", "parts": [{"text": m["content"]}]}
            for m in messages
        ]

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config={
                    "temperature": 0.7,
                    "max_output_tokens": 512,
                },
            )

            return response.text

        except Exception as e:
            logger.exception("Gemini API call failed")
            raise RuntimeError(str(e))
