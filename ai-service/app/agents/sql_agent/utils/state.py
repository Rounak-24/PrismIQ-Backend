from typing import Literal, Optional, TypedDict, Any
from app.agents.sql_agent.models.output_schemas import SQLValidationOutput


class SQLAgentState(TypedDict):
    session_id: str

    data_source: Literal["workspace","uploaded_dataset"]
    dataset_id: str | None
    schema_context: str
    user_question: str
    user_question_explanation: str | None

    main_sql: str | None
    kpi_sql: str | None

    explanation: str

    main_sql_result: list[dict[str, Any]]
    kpi_sql_result: list[dict[str, Any]]

    sql_validation: Optional[SQLValidationOutput]
    retries_count: int
    max_retries: int

    execution_error: str | None