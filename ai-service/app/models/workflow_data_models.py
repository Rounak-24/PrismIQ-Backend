from typing import Any, Literal
from pydantic import BaseModel


class Initworkflow(BaseModel):
    session_id: str
    data_source: Literal["workspace","uploaded_dataset"]
    dataset_id: str | None
    user_message: str
    schema_context: str


class WorkflowResponse(BaseModel):
    message: str | None

    session_id: str
    intent: Literal["query","sql","write","update","delete"]
    intent_reason: str
    resolved_sql_question: str | None
    confidence: float
   
    kpis: list[dict] | None
    chart_config: dict | None
    analytics_title: str | None
    insight_focus: list[str]
    follow_up_questions: list[str]
    sql_explanation: str | None
    main_sql_result: list[dict[str, Any]]
    kpi_sql_result: list[dict[str, Any]]
    sql_execution_error: str | None
    analytics_execution_error: str | None