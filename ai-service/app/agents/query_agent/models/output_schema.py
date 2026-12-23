from typing import List
from pydantic import Field, BaseModel


class QueryAgentOutputSchema(BaseModel):
    answer: str
    follow_up_questions: List[str] = Field(description="The list of follow_up questions suggested by LLM")