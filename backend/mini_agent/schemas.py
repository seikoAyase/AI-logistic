from pydantic import BaseModel
from typing import Any


class ChatRequest(BaseModel):
    conversation_id: int
    message: str


class ChatResponse(BaseModel):
    answer: list[dict]


