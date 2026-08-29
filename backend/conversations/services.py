from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.conversations.models import Conversation

class ConversationService:
    def __init__(self, db: Session):
        self.db=db

    def create(self, user_id: int) -> Conversation:

        conversation = Conversation(
            user_id=user_id,
        )

        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    def get_all(self, user_id: int) -> list[Conversation]:
        return (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.created_at.desc())
            .all()
            )

    def get_by_id(self, conversation_id: int, user_id: int) -> Conversation:
        conversation = (
            self.db.query(Conversation)
            .filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
            .first()
            )

        if conversation is None:
            HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                          detail="conversation not found")

        return conversation