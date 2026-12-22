from pydantic import BaseModel, Field


class SQLValidationOutput(BaseModel):
    is_valid: bool
    reason: str = Field(description="Reason for accepting or rejecting the SQL")


class SQLGenerationOutput(BaseModel):
    main_sql: str
    kpi_sql: str
    explanation: str = Field(description="Brief explanation of the generated SQL queries.")