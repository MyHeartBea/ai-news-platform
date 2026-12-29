from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class AiChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list)
