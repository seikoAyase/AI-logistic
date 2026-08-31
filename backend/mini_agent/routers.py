from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from backend.mini_agent.schemas import ChatRequest, ChatResponse
from backend.conversations.services import ConversationService
from backend.users.models import User
from backend.db.base import get_db
from backend.mini_agent.services import AIService
from backend.core.dependencies import get_current_user

router = APIRouter(prefix="/ai", tags=["AI"])

db_dependency = Depends(get_db)
user_dependency = Depends(get_current_user)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    data: ChatRequest,
    request: Request,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    conversation_service = ConversationService(db)
    await conversation_service.get_by_id(
        conversation_id=data.conversation_id,
        user_id=current_user.id,
    )

    service = AIService(
        db=db,
        current_user=current_user,
        checkpointer=request.app.state.checkpointer,
    )

    answer = await service.chat(
        message=data.message,
        conversation_id=data.conversation_id,
    )

    return ChatResponse(
        answer=answer,
    )
