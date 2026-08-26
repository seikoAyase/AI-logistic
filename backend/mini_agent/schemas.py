from pydantic import BaseModel


class AIChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class AIChatResponse(BaseModel):
    answer: str
    conversation_id: str
