from typing import Literal
from pydantic import BaseModel, Field


class PlannerOutputSchema(BaseModel):
    intent: Literal['direct','sql','write','update','delete','ambiguous']
    reasoning: str = Field(description="The reason behind the decided intent.")
    resolved_question: str = Field(description="The resolved question required for SQL generation")