from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Comment, Message, ModerationStatus, User

router = APIRouter(prefix="/moderation", tags=["moderation"])


def require_moderator(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_moderator:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Moderator access required")
    return current_user


class FlaggedComment(BaseModel):
    id: int
    post_id: int
    author_id: int
    body: str
    moderation_reason: str | None

    class Config:
        from_attributes = True


class FlaggedMessage(BaseModel):
    id: int
    sender_id: int
    recipient_id: int
    body: str
    moderation_reason: str | None

    class Config:
        from_attributes = True


class DecisionPayload(BaseModel):
    action: Literal["allow", "block"]


@router.get("/queue/comments", response_model=list[FlaggedComment])
def flagged_comments(db: Session = Depends(get_db), _: User = Depends(require_moderator)):
    return (
        db.execute(select(Comment).where(Comment.moderation_status == ModerationStatus.FLAGGED))
        .scalars()
        .all()
    )


@router.get("/queue/messages", response_model=list[FlaggedMessage])
def flagged_messages(db: Session = Depends(get_db), _: User = Depends(require_moderator)):
    return (
        db.execute(select(Message).where(Message.moderation_status == ModerationStatus.FLAGGED))
        .scalars()
        .all()
    )


@router.post("/comments/{comment_id}/decision")
def decide_comment(
    comment_id: int,
    payload: DecisionPayload,
    db: Session = Depends(get_db),
    _: User = Depends(require_moderator),
):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    comment.moderation_status = ModerationStatus.ALLOWED if payload.action == "allow" else ModerationStatus.BLOCKED
    db.commit()
    return {"id": comment.id, "moderation_status": comment.moderation_status}


@router.post("/messages/{message_id}/decision")
def decide_message(
    message_id: int,
    payload: DecisionPayload,
    db: Session = Depends(get_db),
    _: User = Depends(require_moderator),
):
    message = db.get(Message, message_id)
    if message is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    message.moderation_status = ModerationStatus.ALLOWED if payload.action == "allow" else ModerationStatus.BLOCKED
    db.commit()
    return {"id": message.id, "moderation_status": message.moderation_status}
