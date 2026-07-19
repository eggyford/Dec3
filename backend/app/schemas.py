from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import ModerationStatus


# --- auth ---

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    is_moderator: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- posts ---

class PostCreate(BaseModel):
    caption: str = Field(default="", max_length=2200)
    image_url: str = Field(max_length=1024)


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author: UserOut
    caption: str
    image_url: str
    created_at: datetime


# --- comments ---

class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=1000)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    author: UserOut
    body: str
    moderation_status: ModerationStatus
    created_at: datetime


# --- messages ---

class MessageCreate(BaseModel):
    recipient_id: int
    body: str = Field(min_length=1, max_length=2000)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_id: int
    recipient_id: int
    body: str
    moderation_status: ModerationStatus
    created_at: datetime
