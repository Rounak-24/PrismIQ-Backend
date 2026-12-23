from typing import Literal
from pydantic import BaseModel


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


class KPIConfig(BaseModel):
    key: str
    label: str
    format: Literal[
        "number",
        "currency",
        "percentage",
        "ratio"
    ]