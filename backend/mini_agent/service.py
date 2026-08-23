from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, ToolMessage

from backend.mini_agent.tools import get_shipment_status
from backend.mini_agent.schemas import AIChatResponse
from backend.core.config import settings

GEMINI_MODEL=settings.gemini_model
GEMINI_API_KEY=settings.gemini_api_key

class AIService:
    def __init__(self, db, current_user):

        self.db=db
        self.current_user=current_user

        self.model = ChatGoogleGenerativeAI(model=GEMINI_MODEL,
                                        google_api_key=GEMINI_API_KEY)

    def chat(self, message: str):

        @tool
        def shipment_status(tracking_number: str) -> dict:
            """
            Get the current status and delivery information
            for one of the current user's shipments.
            """
            return get_shipment_status(
                tracking_number=tracking_number,
                customer_id=self.current_user.id,
                db=self.db
            )

        model_with_tools = self.model.bind_tools([shipment_status])

        messages = [HumanMessage(content=message)]

        response = model_with_tools.invoke(messages)

        if not response.tool_calls:
            return response.text

        tool_call = response.tool_calls[0]
        

        if tool_call["name"] == "shipment_status":

            result = shipment_status.invoke(
            tool_call["args"]
            )

            messages.append(response)

            messages.append(ToolMessage(content=str(result),
                                        tool_call_id=tool_call["id"],))

            final_response = model_with_tools.invoke(messages)

            return final_response.text
