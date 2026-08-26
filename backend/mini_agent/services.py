import json
import logging
import re

from fastapi import HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.mini_agent.memory import ConversationMemory
from backend.shipments.services import ShipmentService
from backend.core.config import settings

logger = logging.getLogger(__name__)

GEMINI_MODEL = settings.gemini_model
GEMINI_API_KEY = settings.gemini_api_key
TRACKING_NUMBER_PATTERN = re.compile(r"\bLOGI-[A-Z0-9]+\b", re.IGNORECASE)

class AIService:
    def __init__(self, db, current_user):

        self.db = db
        self.current_user = current_user
        self.memory = ConversationMemory()
        self.model = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GEMINI_API_KEY,
            retries=0,
        )
        

    async def chat(self, message: str, conversation_id: str | None = None):
        
        logger.info("[AI] request received")
        logger.info("[AI] conversation/user information: user_id=%s", self.current_user.id)
        conversation_id = self._conversation_id(conversation_id)
        history = await self._get_history(conversation_id)

        shipment_service = ShipmentService(self.db)
        shipments = shipment_service.get_customer_shipments(customer_id=self.current_user.id)
        shipment_data = [{
            "tracking_number": shipment.tracking_number,
            "status": self._status_value(shipment.status),
            "origin_city": shipment.origin_city,
            "destination_city": shipment.destination_city,
            "estimated_delivery_at": str(shipment.estimated_delivery_at),
            "declared_value": shipment.declared_value,
            "total_weight": shipment.total_weight,
        } for shipment in shipments]

        local_answer = self._answer_from_shipments(message, shipment_data)
        if local_answer:
            logger.info("[AI] answered from shipment data without Gemini")
            await self._save_exchange(conversation_id, message, local_answer)
            return conversation_id, local_answer

        messages = [
            SystemMessage(content=(
                "You are Logi AI. Answer only using the authenticated user's shipment data. "
                "If the data does not contain the answer, say so clearly. Shipment data: "
                f"{json.dumps(shipment_data, default=str)}"
            )),
            *self._history_to_messages(history),
            HumanMessage(content=message),
        ]

        logger.info("[AI] calling Gemini")
        try:
            response = await self.model.ainvoke(messages)
        except Exception as error:
            error_text = str(error).lower()
            if "429" in error_text or "quota" in error_text or "resource exhausted" in error_text:
                logger.warning("[AI] Gemini quota exceeded")
                fallback_answer = self._quota_fallback_answer(shipments)
                await self._save_exchange(conversation_id, message, fallback_answer)
                return conversation_id, fallback_answer
            if "404" in error_text or "not_found" in error_text or "modelnotfound" in error_text:
                logger.warning("[AI] Gemini model is not available: %s", GEMINI_MODEL)
                fallback_answer = self._model_unavailable_answer()
                await self._save_exchange(conversation_id, message, fallback_answer)
                return conversation_id, fallback_answer
            logger.exception("[AI] Gemini request failed")
            raise HTTPException(status_code=502, detail="The AI service is temporarily unavailable.") from error

        logger.info("[AI] Gemini response received")
        logger.info("[AI] request completed")
        await self._save_exchange(conversation_id, message, response.text)
        return conversation_id, response.text

    def _answer_from_shipments(self, message: str, shipments: list[dict]) -> str | None:
        normalized_message = message.lower()
        tracking_number = self._extract_tracking_number(message)

        if tracking_number:
            shipment = next(
                (
                    item
                    for item in shipments
                    if item["tracking_number"].upper() == tracking_number
                ),
                None,
            )

            if shipment is None:
                return f"I could not find shipment {tracking_number} in your account."

            return (
                f"{shipment['tracking_number']} is {self._humanize_status(shipment['status'])}. "
                f"Route: {shipment['origin_city']} to {shipment['destination_city']}. "
                f"Estimated delivery: {shipment['estimated_delivery_at'] or 'not set'}."
            )

        shipment_keywords = (
            "shipment",
            "shipments",
            "track",
            "tracking",
            "where",
            "delivery",
            "deliveries",
            "status",
            "parcel",
            "package",
            "груз",
            "грузы",
            "посыл",
            "достав",
            "статус",
            "трек",
            "отправ",
            "заказ",
        )

        if not any(keyword in normalized_message for keyword in shipment_keywords):
            if self._is_greeting(normalized_message):
                return (
                    "Hi. I can help with your shipments, delivery statuses, routes, "
                    "ETAs, and tracking numbers."
                )

            return None

        if not shipments:
            return "I do not see any shipments in your account yet."

        lines = [
            f"You have {len(shipments)} shipment{'s' if len(shipments) != 1 else ''}:"
        ]
        for shipment in shipments[:8]:
            lines.append(
                "- "
                f"{shipment['tracking_number']}: "
                f"{self._humanize_status(shipment['status'])}, "
                f"{shipment['origin_city']} to {shipment['destination_city']}, "
                f"ETA {shipment['estimated_delivery_at'] or 'not set'}"
            )

        if len(shipments) > 8:
            lines.append(f"...and {len(shipments) - 8} more.")

        return "\n".join(lines)

    def _extract_tracking_number(self, message: str) -> str | None:
        match = TRACKING_NUMBER_PATTERN.search(message)
        if match is None:
            return None

        return match.group(0).upper()

    def _status_value(self, status) -> str:
        return getattr(status, "value", str(status))

    def _humanize_status(self, status: str) -> str:
        return status.replace("_", " ").lower()

    def _conversation_id(self, conversation_id: str | None) -> str:
        if conversation_id:
            return f"user:{self.current_user.id}:{conversation_id}"

        return f"user:{self.current_user.id}:default"

    async def _get_history(self, conversation_id: str) -> list[dict]:
        try:
            return await self.memory.get_history(conversation_id)
        except Exception:
            logger.exception("[AI] could not load conversation memory")
            return []

    async def _save_exchange(self, conversation_id: str, user_message: str, assistant_answer: str) -> None:
        try:
            await self.memory.add_message(conversation_id, "user", user_message)
            await self.memory.add_message(conversation_id, "assistant", assistant_answer)
        except Exception:
            logger.exception("[AI] could not save conversation memory")

    def _history_to_messages(self, history: list[dict]):
        messages = []
        for item in history:
            role = item.get("role")
            content = item.get("content")

            if not content:
                continue

            if role == "assistant":
                messages.append(AIMessage(content=content))
            elif role == "user":
                messages.append(HumanMessage(content=content))

        return messages

    def _is_greeting(self, message: str) -> bool:
        return message.strip() in {
            "hi",
            "hello",
            "hey",
            "привет",
            "здравствуй",
            "здравствуйте",
            "салам",
        }

    def _quota_fallback_answer(self, shipments: list) -> str:
        if not shipments:
            return (
                "Gemini quota is exhausted right now, and I do not see any shipments "
                "in your account to answer from locally."
            )

        return (
            "Gemini quota is exhausted right now, so I cannot answer free-form AI "
            "questions. I can still answer shipment questions locally: ask about a "
            "tracking number like "
            f"{shipments[0].tracking_number}, or ask for your shipment statuses."
        )

    def _model_unavailable_answer(self) -> str:
        return (
            f"The configured Gemini model '{GEMINI_MODEL}' is not available for this API key. "
            "Update GEMINI_MODEL in .env to a currently available model, for example "
            "'gemini-3.6-flash', then restart the backend."
        )

