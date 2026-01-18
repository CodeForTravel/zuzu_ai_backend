# app/services/chat_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import ChatSession, ChatMessage
import uuid
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload


class ChatService:
    @staticmethod
    async def create_session(db: AsyncSession, user_id: uuid.UUID | None = None, metadata=None) -> ChatSession:
        session = ChatSession(user_id=user_id, metadata=metadata)
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    @staticmethod
    async def add_message(db: AsyncSession, session_id: uuid.UUID, role: str, content: str, metadata=None):
        message = ChatMessage(session_id=session_id, role=role, content=content, metadata=metadata)
        db.add(message)
        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def get_session_messages(db: AsyncSession, session_id: uuid.UUID, limit: int = 50):
        result = await db.execute(
            ChatMessage.__table__.select().where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at)
        )
        return result.fetchall()

    @staticmethod
    async def get_sessions(
        db: AsyncSession,
        user_id: uuid.UUID | None = None,
        limit: int = 50,
    ):
        stmt = select(ChatSession).order_by(ChatSession.last_active_at.desc())
        if user_id:
            stmt = stmt.where(ChatSession.user_id == user_id)
        result = await db.execute(stmt.limit(limit))
        return result.scalars().all()

    @staticmethod
    async def get_session_with_messages(db: AsyncSession, session_id: uuid.UUID) -> ChatSession | None:
        """
        Fetch a chat session along with all its messages in chronological order.
        """
        stmt = (
            select(ChatSession)
            .options(selectinload(ChatSession.messages))  # eager load messages
            .where(ChatSession.id == session_id)
        )
        result = await db.execute(stmt)
        session = result.scalars().first()

        if session:
            # Sort messages by created_at ascending (oldest first)
            session.messages.sort(key=lambda m: m.created_at)

        return session

    @staticmethod
    async def get_all_sessions_with_messages(db: AsyncSession, user_id: uuid.UUID | None = None) -> list[ChatSession]:
        """
        Fetch all sessions for a user, including their messages.
        """
        stmt = select(ChatSession).options(selectinload(ChatSession.messages))
        if user_id:
            stmt = stmt.where(ChatSession.user_id == user_id)

        result = await db.execute(stmt)
        sessions = result.scalars().all()

        # Sort messages in each session
        for session in sessions:
            session.messages.sort(key=lambda m: m.created_at)

        return sessions
