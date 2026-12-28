from typing import Annotated, Any, Literal, TypedDict
from langgraph.graph.message import BaseMessage, add_messages


class AnalyticsAgentState(TypedDict):
    session_id: str
    messages: Annotated[list[BaseMessage], add_messages]
    data_source: Literal["workspace","uploaded_dataset"]
    resolved_user_question: str | None

    kpis: list[dict]
    chart_config: dict

    analytics_title: str
    insight_focus: list[str]
    follow_up_questions: list[str]
    business_recommendations: str | None
    analytics_summary: str | None

    main_sql_result: list[dict[str, Any]]
    kpi_sql_result: list[dict[str, Any]]
    sql_explanation: str