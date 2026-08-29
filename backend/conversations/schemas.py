from datetime import datetime
from pydantic import BaseModel, ConfigDict

class ConversationCreate(BaseModel):
    pass

class ConversationResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)