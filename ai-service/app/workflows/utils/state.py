from typing import Annotated, Any, Literal, TypedDict
from langgraph.graph.message import BaseMessage, add_messages


class ParentWorkflowState(TypedDict):
    session_id: str

    data_source: Literal["workspace","uploaded_dataset"]
    dataset_id: str | None
    schema_context: str

    messages: Annotated[list[BaseMessage], add_messages]

    intent: Literal["query","sql","write","update","delete"]
    intent_reason: str
    resolved_user_question: str | None 

    main_sql: str | None
    kpi_sql: str | None
    sql_explanation: str | None

    kpis: list[dict] | None
    chart_config: dict | None
    insight_focus: list[str] | None
    analytics_title: str | None
    analytics_summary: str | None
    business_recommendations: str | None
    
    follow_up_questions: list[str] | None

    main_sql_result: list[dict[str, Any]] | None
    kpi_sql_result: list[dict[str, Any]] | None

    sql_execution_error: str | None
    analytics_execution_error: str | None