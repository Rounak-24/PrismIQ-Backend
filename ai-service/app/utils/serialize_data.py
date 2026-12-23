from app.models.message_model import MessageModel, MESSAGE_SENDER_AI, MESSAGE_SENDER_USER
from app.models.dashboard_model import DashboardModel
from app.models.socket_data_model import SocketData
from app.agents.sql_agent.utils.state import GraphState
from datetime import datetime, timezone, date
from typing import TypedDict, Any

from app.models.workflow_data_models import WorkflowResponse

class FinalKPIResult(TypedDict):
    label: str
    unit: str
    value: int


def serialize_SocketData_to_MessageModel(socket_data:SocketData)->MessageModel:
    return MessageModel(
        sessionId = socket_data.sessionId,  
        content = socket_data.text,
        sentAt = socket_data.sentAt,
        senderName = socket_data.senderName,
        senderType = MESSAGE_SENDER_USER,
        dashboard = None,
        clientSideMessageId = socket_data.clientSideMessageId,
        follow_up_questions = []
    )
    

def serialize_WorkflowResponse_to_MessageModel(response:WorkflowResponse)->MessageModel:
    
    kpi_config_arr = response.kpis
    follow_up_questions = response.follow_up_questions
    chart = response.chart_config

    dashboard_data_dict = None

    if (len(kpi_config_arr)!= 0) and chart is not None:
        print("inside loop")

        main_sql_result = response.sql_query_result
        kpi_result = response.kpi_result
        final_kpi_result:list[dict[str,Any]] = []

        for kpi_config in kpi_config_arr:
            key = kpi_config.get("key")
            label = kpi_config.get("label")
            unit = kpi_config.get("format")
            value = kpi_result[0].get(key)
            if isinstance(value, datetime):
                value = value.isoformat()

            final_data = FinalKPIResult(
                label=label,
                unit=unit,
                value=value
            )
            final_kpi_result.append(final_data)

        print(final_kpi_result)
        dashboard_data = DashboardModel(
            title = response.analysis_description,
            insightFocus = response.insight_focus,
            chart = response.chart_config,
            kpis = final_kpi_result,
            chart_data = main_sql_result
        )

        dashboard_data_dict = dashboard_data.model_dump()

    message_data = MessageModel(
        sessionId = response.session_id,
        senderType = MESSAGE_SENDER_AI,
        senderName = None,
        sentAt = datetime.now(timezone.utc),
        content = response.message,
        dashboard = dashboard_data_dict,
        follow_up_questions = follow_up_questions
    )

    return message_data


def make_json_serializable(data):
    """Recursively converts datetime and date objects to ISO format strings."""
    if isinstance(data, dict):
        return {key: make_json_serializable(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [make_json_serializable(item) for item in data]
    elif isinstance(data, (datetime, date)):
        return data.isoformat()
    return data