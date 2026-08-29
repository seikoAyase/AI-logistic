from langchain.agents import create_agent

def create_shipment_agent(model, tools, checkpointer):

    return create_agent(
        model=model,
        tools=tools,
        system_prompt="""
        You are a helpful shipment assistant.

        You can help users with their shipments.
        Use tools when you need shipment information.
        """,
        checkpointer=checkpointer
    )