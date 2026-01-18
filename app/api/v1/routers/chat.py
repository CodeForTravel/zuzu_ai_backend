# app/api/routes/chat.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.services.chat_service import ChatService
from app.llm.factory import get_llm
from app.db.models import ChatSession
from pydantic import BaseModel
import uuid
from typing import List
from datetime import datetime
from app.services.context_service import ContextService


router = APIRouter()


class ChatRequest(BaseModel):
    user_id: uuid.UUID | None = None
    session_id: uuid.UUID | None = None
    message: str


class ChatResponse(BaseModel):
    session_id: uuid.UUID
    reply: str


class ChatMessageResponse(BaseModel):
    role: str
    content: str
    created_at: str


class ChatSessionResponse(BaseModel):
    session_id: uuid.UUID
    user_id: uuid.UUID | None
    started_at: str
    last_active_at: str
    messages: List[ChatMessageResponse] = []


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    llm = get_llm()

    # Create session if not provided
    if not request.session_id:
        session = await ChatService.create_session(
            db,
            user_id=request.user_id,
        )
    else:
        session = await db.get(ChatSession, request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        if session.user_id != request.user_id:
            raise HTTPException(
                status_code=403,
                detail="Session does not belong to this user",
            )

    # Save user message
    await ChatService.add_message(
        db,
        session_id=session.id,
        role="user",
        content=request.message,
    )

    # 3️⃣ Retrieve relevant context (RAG)
    contexts = await ContextService.retrieve_context(
        db=db,
        user_id=request.user_id,
        query=request.message,
        limit=4,
    )

    context_text = "\n\n".join(c.content for c in contexts)

    # 3️⃣ Load recent messages for context (important)
    history = await ChatService.get_session_messages(
        db,
        session_id=session.id,
        limit=6,
    )
    messages = []
    # 5️⃣ Inject context as SYSTEM message (important)
    if context_text:
        messages.append(
            {
                "role": "system",
                "content": (
                    "Use the following context to answer the user question. "
                    "If the answer is not in the context, say you don't know.\n\n"
                    f"{context_text}"
                ),
            }
        )
    messages.extend({"role": msg.role, "content": msg.content} for msg in history)

    reply = await llm.chat(messages)

    # Save assistant message
    await ChatService.add_message(
        db,
        session_id=session.id,
        role="assistant",
        content=reply,
    )
    return ChatResponse(
        session_id=session.id,
        reply=reply,
    )


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(user_id: uuid.UUID | None = None, db: AsyncSession = Depends(get_db)):
    # Fetch all sessions with their messages
    sessions = await ChatService.get_all_sessions_with_messages(db=db, user_id=user_id)

    # Convert to Pydantic response
    return [
        ChatSessionResponse(
            session_id=s.id,
            user_id=s.user_id,
            started_at=s.started_at.isoformat(),
            last_active_at=s.last_active_at.isoformat(),
            messages=[
                ChatMessageResponse(role=m.role, content=m.content, created_at=m.created_at.isoformat())
                for m in s.messages
            ],
        )
        for s in sessions
    ]
