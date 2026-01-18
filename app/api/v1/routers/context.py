from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.services.context_service import ContextService
from app.db.database import get_db
import uuid

router = APIRouter()


class ContextUploadRequest(BaseModel):
    user_id: uuid.UUID
    session_id: uuid.UUID | None = None
    text: str


@router.post("/context/upload")
async def upload_context(request: ContextUploadRequest, db=Depends(get_db)):
    await ContextService.store_context(db, request.user_id, request.session_id, request.text)
    return {"status": "context stored"}
