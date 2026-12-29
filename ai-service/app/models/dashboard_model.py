from pydantic import BaseModel
from typing import Literal, Any

class ChartConfig(BaseModel):
    type: Literal[
        "bar",
        "line",
        "pie",
        "scatter",
        "none"
    ]

    xAxis: str | None = None
    yAxis: list[str] = []
    title: str | None = None

class DashboardModel(BaseModel):
    title: str
    summary: str
    business_recommendations: str | None = None
    insightFocus: list[str] = []
    kpis: list[dict] = []
    chart: ChartConfig
    chart_data: list[dict[str,Any]]