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
    """

    response:AnalyticsAgentOutput = await openai.with_structured_output(AnalyticsAgentOutput).ainvoke([
        SystemMessage(ANALYTICS_PROMPT), *messages, HumanMessage(content=user_prompt)
    ])

    summary_with_recommendations = f"Summery:{response.summary}\nRecommendations:{response.business_recommendations}"

    return {
        "confidence": response.confidence,

        "kpis": [
            kpi.model_dump()
            for kpi in response.kpis
        ],

        "messages": [AIMessage(content=summary_with_recommendations)] if response.summary or response.business_recommendations else messages,
        "chart_config": response.chart.model_dump(),
        "insight_focus": response.insightFocus,
        "follow_up_questions": response.followUpQuestions,
    }