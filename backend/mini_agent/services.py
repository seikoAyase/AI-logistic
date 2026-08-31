from langchain_google_genai import ChatGoogleGenerativeAI

from backend.core.config import settings
from backend.shipments.services import ShipmentService
from backend.issues.services import ShipmentIssueService
from backend.mini_agent.tools import create_shipment_tools
from backend.mini_agent.agent import create_shipment_agent


class AIService:
    def __init__(self, db, current_user, checkpointer):
        self.current_user = current_user
        self.shipment_service = ShipmentService(db)
        self.issue_service = ShipmentIssueService(db)

        self.model = ChatGoogleGenerativeAI(
            model=settings.gemini_model.replace(" ", ""),
            google_api_key=settings.gemini_api_key,
        )

        self.tools = create_shipment_tools(
            shipment_service=self.shipment_service,
            issue_service=self.issue_service,
            current_user=self.current_user,
        )

        self.agent = create_shipment_agent(
            model=self.model,
            tools=self.tools,
            checkpointer=checkpointer,
        )

    async def chat(self, message: str, conversation_id: int):
        result = await self.agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": message,
                    }
                ]
            },
            {
                "configurable": {
                    "thread_id": str(conversation_id)
                }
            },
        )
        
        return result["messages"][-1].content