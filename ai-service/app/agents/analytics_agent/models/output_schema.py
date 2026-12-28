from pydantic import BaseModel, Field

from app.agents.analytics_agent.models.chart_and_kpi_models import KPIConfig, ChartConfig


class AnalyticsAgentOutput(BaseModel):
    title: str = Field(description="Title of the analysis")
    summary: str | None = Field(description="brief summary about the analysis")
    message: str | None = Field(description="Conversational response answering the user's question, to be displayed to the user")
    insight_focus: list[str] = Field(description="Insights involved in the analysis")
    follow_up_questions: list[str]
    business_recommendations: str | None

    chart_config: ChartConfig
    kpis: list[KPIConfig]