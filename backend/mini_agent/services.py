from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, ToolMessage

from backend.mini_agent.tools import get_shipment_status
from backend.shipments.services import ShipmentService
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

        shipment_service = ShipmentService(self.db)

        @tool
        def get_my_shipments() -> list[dict]:
            """
            Get all shipments belonging to the current user
            """
            shipments = shipment_service.get_customer_shipments(
                customer_id=self.current_user.id,
            )
            result = []

            for shipment in shipments:
                result.append({
                    "tracking_number": shipment.tracking_number,
                    "status": shipment.status,
                })

            return result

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

        model_with_tools = self.model.bind_tools([
            shipment_status,
            get_my_shipments,
            ])
        tools_by_name = {
            "shipment_status": shipment_status,
            "get_my_shipments": get_my_shipments,
        }

        messages = [HumanMessage(content=message)]
        response = model_with_tools.invoke(messages)

        if not response.tool_calls:
            return response.text

        messages.append(response)
        for tool_call in response.tool_calls:
            selected_tool = tools_by_name.get(tool_call["name"])
            if selected_tool is None:
                result = {
                    "success": False,
                    "message": f"Unknown tool: {tool_call['name']}"
                }
            else:
                result = selected_tool.invoke(tool_call["args"])

            messages.append(ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            ))

        final_response = model_with_tools.invoke(messages)
        return final_response.text

