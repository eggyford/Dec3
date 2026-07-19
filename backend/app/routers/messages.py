from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Message, ModerationLog, ModerationStatus, User
from app.moderation import moderate_text
from app.schemas import MessageCreate, MessageOut

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
def send_message(
    payload: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    recipient = db.get(User, payload.recipient_id)
    if recipient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipient not found")
    if recipient.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot message yourself")

    result = moderate_text(payload.body)

    message = Message(
        sender_id=current_user.id,
        recipient_id=recipient.id,
        body=payload.body,
        moderation_status=result.status,
        moderation_reason=result.reason,
    )
    db.add(message)
    db.flush()

    db.add(
        ModerationLog(
            content_type="message",
            content_id=message.id,
            user_id=current_user.id,
            action=result.status,
            reason=result.reason,
            matched_terms=", ".join(result.matched_terms) or None,
        )
    )
    db.commit()

    if result.status == ModerationStatus.BLOCKED:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Message blocked by content moderation.", "reason": result.reason},
        )

    db.refresh(message)
    return message


@router.get("/thread/{other_user_id}", response_model=list[MessageOut])
def get_thread(
    other_user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.execute(
            select(Message)
            .where(
                Message.moderation_status != ModerationStatus.BLOCKED,
                or_(
                    and_(Message.sender_id == current_user.id, Message.recipient_id == other_user_id),
                    and_(Message.sender_id == other_user_id, Message.recipient_id == current_user.id),
                ),
            )
            .order_by(Message.created_at.asc())
        )
        .scalars()
        .all()
    )
