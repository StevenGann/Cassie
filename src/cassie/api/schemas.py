"""Pydantic request/response models."""

from typing import Literal

from pydantic import BaseModel, Field

Channel = Literal["text", "voice"]


class ChatRequest(BaseModel):
    """POST /users/{user_id}/chat request body."""

    message: str = Field(..., min_length=1)
    channel: Channel = Field(default="text", description="Communication medium: text or voice")


class ChatResponse(BaseModel):
    """POST /users/{user_id}/chat response."""

    response: str
    conversation_id: str


class DebugChatResponse(BaseModel):
    """Debug chat response with pipeline stages."""

    response: str
    conversation_id: str
    provider: str | None
    system_prompt: str
    raw_response: str
    after_bleed_strip: str
    after_observations: str
    cassie_notes: list[str]
    user_notes: list[str]
    after_skills: str
    after_censorship: str
