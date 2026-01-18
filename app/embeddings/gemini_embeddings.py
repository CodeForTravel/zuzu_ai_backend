from google import genai
import os
from app.core.config import settings


class GeminiEmbeddingClient:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_EMBEDDING_MODEL

    async def embed(self, text: str) -> list[float]:
        response = await self.client.aio.models.embed_content(
            model=self.model,
            contents=text,
        )
        return response.embeddings[0].values
