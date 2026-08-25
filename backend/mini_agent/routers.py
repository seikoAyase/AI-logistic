from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.mini_agent.schemas import AIChatRequest, AIChatResponse
from backend.users.models import User
from backend.db.base import get_db
from backend.mini_agent.services import AIService
from backend.core.dependencies import get_current_user

router = APIRouter(prefix="/ai", tags=["AI"])

db_dependency = Depends(get_db)
user_dependency = Depends(get_current_user)

@router.post("/chat", response_model=AIChatResponse)
def chat(data: AIChatRequest, db: Session = db_dependency, current_user: User = user_dependency):

    service = AIService(db=db, current_user=current_user)

    answer = service.chat(data.message)

    return AIChatResponse(
        answer=answer
    )
