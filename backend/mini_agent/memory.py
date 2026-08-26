import json 
from backend.core.redis import redis_client

class ConversationMemory:
    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages

    def _get_key(self, conversation_id: str) -> str:
        return f"chat:{conversation_id}"

    async def add_message(self, conversation_id: str, role: str, content: str) -> None:
        key = self._get_key(conversation_id)

        message = {
            "role": role,
            "content": content
        }
        await redis_client.rpush(key, json.dumps(message))
        await redis_client.ltrim(key, -self.max_messages, -1)

    async def get_history(self, conversation_id: str) -> list[dict]:
        key = self._get_key(conversation_id)
        messages = await redis_client.lrange(key, 0, -1)

        return [
            json.loads(message)
            for message in messages
        ]

    async def clear(self, conversation_id: str)->None:
        key = self._get_key(conversation_id)

        await redis_client.delete(key)