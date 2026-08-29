from langchain.agents import create_agent

from backend.core.config import settings


def create_shipment_agent(model, tools):

    return create_agent(
        model=model,
        tools=tools,
        system_prompt="""
        You are a helpful shipment assistant.

        You can help users with their shipments.
        Use tools when you need shipment information.
        """
    )