from typing import Annotated, Literal, TypedDict
from langgraph.graph.message import BaseMessage, add_messages


class PlannerAgentState(TypedDict):
    session_id: str
    messages: Annotated[list[BaseMessage], add_messages]
    intent: Literal["query","sql","write","update","delete","ambiguous"]
    reasoning: str
    resolved_question: str