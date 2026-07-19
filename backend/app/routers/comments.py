from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Comment, ModerationLog, ModerationStatus, Post, User
from app.moderation import moderate_text
from app.schemas import CommentCreate, CommentOut

router = APIRouter(prefix="/posts/{post_id}/comments", tags=["comments"])


@router.post("", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(
    post_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    result = moderate_text(payload.body)

    comment = Comment(
        post_id=post_id,
        author_id=current_user.id,
        body=payload.body,
        moderation_status=result.status,
        moderation_reason=result.reason,
    )
    db.add(comment)
    db.flush()  # assign comment.id before logging

    db.add(
        ModerationLog(
            content_type="comment",
            content_id=comment.id,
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
            detail={"message": "Comment blocked by content moderation.", "reason": result.reason},
        )

    db.refresh(comment)
    return comment


@router.get("", response_model=list[CommentOut])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    return (
        db.execute(
            select(Comment)
            .where(Comment.post_id == post_id, Comment.moderation_status == ModerationStatus.ALLOWED)
            .order_by(Comment.created_at.asc())
        )
        .scalars()
        .all()
    )
