"""AI Chat SSE endpoint (text, voice audio, or bill photo) and history."""

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.orchestrator import run_agent_stream
from app.core.errors import AppError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user
from app.models import Conversation

router = APIRouter(tags=["chat"])

ALLOWED_MEDIA = {"image/jpeg", "image/png", "image/webp", "audio/mpeg", "audio/wav", "audio/ogg"}
MAX_MEDIA_BYTES = 5 * 1024 * 1024


@router.post("/chat")
async def chat_stream(
    message: str = Form(default=""),
    file: UploadFile | None = File(default=None),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """Stream agent planning, tool steps, approval requests, and final answer over SSE."""
    media_bytes: bytes | None = None
    media_mime: str | None = None

    if file is not None:
        if file.content_type not in ALLOWED_MEDIA:
            raise AppError("INVALID_MEDIA", f"Unsupported file type: {file.content_type}")
        media_bytes = await file.read()
        if len(media_bytes) > MAX_MEDIA_BYTES:
            raise AppError("FILE_TOO_LARGE", "Uploaded file exceeds 5 MB limit.")
        media_mime = file.content_type

    if not message.strip() and not media_bytes:
        raise AppError("EMPTY_INPUT", "Please type a message, speak, or attach a bill photo.")

    return StreamingResponse(
        run_agent_stream(
            db=db,
            user=user,
            message=message.strip(),
            media_bytes=media_bytes,
            media_mime=media_mime,
        ),
        media_type="text/event-stream",
    )


@router.get("/chat/history")
def chat_history(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """Return recent conversation messages for the current user."""
    rows = list(
        db.scalars(
            select(Conversation)
            .where(
                Conversation.business_id == user.business_id,
                Conversation.user_id == user.user_id,
            )
            .order_by(Conversation.timestamp.desc())
            .limit(40)
        ).all()
    )
    return [
        {
            "id": str(r.id),
            "role": r.role,
            "content": r.content,
            "tool_calls": r.tool_calls_json,
            "timestamp": r.timestamp.isoformat(),
        }
        for r in reversed(rows)
    ]
