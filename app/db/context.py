from sqlalchemy import Column, UUID, Text, DateTime, ForeignKey
from pgvector.sqlalchemy import Vector
from sqlalchemy.sql import func
import uuid
from app.db.base import Base


class ContextEmbedding(Base):
    __tablename__ = "context_embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    session_id = Column(UUID(as_uuid=True), nullable=True)

    content = Column(Text, nullable=False)
    embedding = Column(Vector(768), nullable=False)  # Gemini embedding size
    created_at = Column(DateTime(timezone=True), server_default=func.now())
