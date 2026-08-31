from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.conversations.schemas import ConversationResponse
from backend.conversations.services import ConversationService
from backend.core.dependencies import db_dependency, user_dependency
from backend.users.models import User

router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    service = ConversationService(db)
    return await service.create(user_id=current_user.id)


@router.get("", response_model=list[ConversationResponse])
async def get_conversations(
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    service = ConversationService(db)
    return await service.get_all(user_id=current_user.id)


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    service = ConversationService(db)
    return await service.get_by_id(
        conversation_id=conversation_id,
        user_id=current_user.id,
    )