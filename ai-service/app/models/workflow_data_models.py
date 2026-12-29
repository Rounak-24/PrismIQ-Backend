from typing import Any, Literal
from pydantic import BaseModel


class Initworkflow(BaseModel):
    session_id: str
    data_source: Literal["workspace","uploaded_dataset"] = None
    dataset_id: str = None
    user_message: str
    schema_context: str = None


class WorkflowResponse(BaseModel):
    message: str
    session_id: str

    analytics_title: str | None = None
    analytics_summary: str | None = None
    business_recommendations: str | None = None
    kpis: list[dict] | None = None
    chart_config: dict | None = None
    insight_focus: list[str] | None = None

    follow_up_questions: list[str] | None = None

    main_sql_result: list[dict[str,Any]] | None = None
    kpi_sql_result: list[dict[str,Any]] | None = None