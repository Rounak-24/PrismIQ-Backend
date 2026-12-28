import json

from langsmith import traceable
from langchain.messages import SystemMessage, HumanMessage, AIMessage

from app.agents.analytics_agent.models.output_schema import AnalyticsAgentOutput
from app.agents.analytics_agent.prompts.analytics_prompt import ANALYTICS_PROMPT
from app.agents.analytics_agent.utils.state import AnalyticsAgentState
from app.agents.llm.openai_llm import openai


@traceable(name="analytics_node_fn")
async def analytics_node(state:AnalyticsAgentState):
    messages = state['messages']

    user_prompt = f"""
    SQL EXPLANATION: {state['sql_explanation']}
    MAIN SQL RESULTS: {json.dumps(state['main_sql_result'], default=str, indent=2)}
    KPI SQL RESULTS: {json.dumps(state['kpi_sql_result'], default=str, indent=2)}
    Data Source: {state['data_source']}
    Resolved user question: {state['resolved_user_question']}
    """

    response:AnalyticsAgentOutput = await openai.with_structured_output(AnalyticsAgentOutput).ainvoke([
        SystemMessage(ANALYTICS_PROMPT), *messages, HumanMessage(content=user_prompt)
    ])

    message_to_user = f"{response.message}\n{response.business_recommendations}" if response.business_recommendations else response.message

    return {
        "kpis": [
            kpi.model_dump()
            for kpi in response.kpis
        ],

        "messages": [AIMessage(content=message_to_user)],
        "chart_config": response.chart_config.model_dump(),
        "insight_focus": response.insight_focus,
        "follow_up_questions": response.follow_up_questions,
        "analytics_title": response.title,
        "analytics_summary": response.summary,
        "business_recommendations": response.business_recommendations,
    }