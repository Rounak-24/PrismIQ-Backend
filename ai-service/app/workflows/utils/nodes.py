from langsmith import traceable
from langchain.messages import AIMessage

from app.agents.analytics_agent.utils.state import AnalyticsAgentState
from app.agents.planner_agent.utils.state import PlannerAgentState
from app.agents.query_agent.utils.state import QueryAgentState
from app.agents.sql_agent.utils.state import SQLAgentState
from app.workflows.utils.state import ParentWorkflowState
from app.agents.planner_agent.agent import planner_agent
from app.agents.sql_agent.agent import sql_agent
from app.agents.analytics_agent.agent import analytics_agent
from app.agents.query_agent.agent import query_agent


traceable(name="planner_agent_fn")
async def planner_agent_node(state:ParentWorkflowState):
    initial_state = PlannerAgentState(session_id=state['session_id'], messages=state['messages'])

    config = { "configurable":{"thread_id": state['session_id']} }
    response:PlannerAgentState = await planner_agent.ainvoke(input=initial_state, config=config)

    return {'intent':response['intent'], 'intent_reason':response['reasoning'], 'resolved_sql_question':response['resolved_question']}


@traceable(name="sql_agent_fn")
async def sql_agent_node(state:ParentWorkflowState):

    initial_state = SQLAgentState(
        session_id = state['session_id'],
        schema_context = state['schema_context'],
        dataset_id = state['dataset_id'],
        user_question = state['resolved_sql_question'],
        data_source = state['data_source']
    )

    result:SQLAgentState = await sql_agent.ainvoke(initial_state,config = { "configurable":{"thread_id": state['session_id']} })

    return {
        'main_sql_result': result['main_sql_result'],
        'kpi_sql_result': result['kpi_sql_result'],
        'sql_explanation': result['explanation'],
        'sql_execution_error': result['execution_error']
    }


@traceable(name="analytics_agent_fn")
async def analytics_agent_node(state:ParentWorkflowState):
    initial_state = AnalyticsAgentState(
        data_source = state['data_source'],
        main_sql_result = state['main_sql_result'],
        kpi_sql_result = state['kpi_sql_result'],
        messages = state['messages'],
        sql_explanation = state['sql_explanation']
    )

    config = { "configurable":{"thread_id": state['session_id']} }
    result:AnalyticsAgentState = await analytics_agent.ainvoke(initial_state,config)

    return {
        'chart_config': result['chart_config'],
        'follow_up_questions': result['follow_up_questions'],
        'insight_focus': result['insight_focus'],
        'kpis': result['kpis'],
        'analytics_execution_error': result['execution_error'],
        'messages': result['messages'],
        'analytics_title': result['analytics_title'],
    }
    

@traceable(name="general_query_agent_fn")
async def general_query_agent_node(state:ParentWorkflowState):
    initial_state = QueryAgentState(
        session_id = state['session_id'],
        messages = state['messages'],
        intent = state['intent'],
        intent_reason = state['intent_reason'],
    )

    config = { "configurable":{"thread_id": state['session_id']} }
    result:QueryAgentState = await query_agent.ainvoke(initial_state,config)

    return { 'messages': result['messages'] }