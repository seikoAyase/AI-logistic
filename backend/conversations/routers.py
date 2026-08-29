from fastapi import APIRouter, status
from sqlalchemy.orm import Session
from backend.conversations.models import Conversation
from backend.conversations.schemas import ConversationResponse, ConversationCreate
from backend.conversations.services import ConversationService
from backend.core.dependencies import db_dependency, user_dependency
from backend.users.models import User

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(db: Session = db_dependency, current_user: User = user_dependency):
    service = ConversationService(db)

    return service.create(
        user_id=current_user.id
        )

@router.get("", response_model=list[ConversationResponse])
def get_conversations(db=db_dependency, current_user=user_dependency,):
    service = ConversationService(db)

    return service.get_all(
        user_id=current_user.id
        )


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(conversation_id: int, db=db_dependency, current_user=user_dependency):
    service = ConversationService(db)

    return service.get_by_id(
        conversation_id=conversation_id,
        user_id=current_user.id
        )