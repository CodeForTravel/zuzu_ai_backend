# scripts/init_db.py
import asyncio
from app.db.base import Base
from app.db.database import engine
from sqlalchemy import text


async def test_conn():
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        row = result.fetchone()  # ❌ do NOT await the row itself
        print("DB connected:", row)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created successfully.")


async def main():
    await test_conn()
    await init_db()


if __name__ == "__main__":
    asyncio.run(main())
