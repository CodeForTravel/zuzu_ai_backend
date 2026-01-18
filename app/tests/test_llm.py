import asyncio
from app.llm.factory import get_llm


async def test_gemini():
    llm = get_llm()

    response = await llm.chat(
        [
            {"role": "user", "content": "Say hello in one sentence"},
        ]
    )

    print(response)


if __name__ == "__main__":
    asyncio.run(test_gemini())
