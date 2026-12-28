from typing import Annotated, Literal, TypedDict
from langgraph.graph.message import BaseMessage, add_messages


class QueryAgentState(TypedDict):
    session_id: str
    intent: Literal["sql","write","update","delete","direct","ambiguous"]
    intent_reason: str
    messages: Annotated[list[BaseMessage], add_messages]
    resolved_user_question: str
    follow_up_questions: list[str]