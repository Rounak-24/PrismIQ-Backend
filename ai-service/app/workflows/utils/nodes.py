from langsmith import traceable
from langchain.messages import AIMessage, RemoveMessage

from app.agents.analytics_agent.utils.state import AnalyticsAgentState
from app.agents.planner_agent.utils.state import PlannerAgentState
from app.agents.query_agent.utils.state import QueryAgentState
from app.agents.sql_agent.utils.state import SQLAgentState
from app.workflows.utils.state import ParentWorkflowState
from app.agents.planner_agent.agent import planner_agent
from app.agents.sql_agent.agent import sql_agent
from app.agents.analytics_agent.agent import analytics_agent
from app.agents.query_agent.agent import query_agent


def get_config(session_id:str):
    return { "configurable":{"thread_id": session_id} }


traceable(name="planner_agent_fn")
async def planner_agent_node(state:ParentWorkflowState):
    initial_state = PlannerAgentState(session_id=state['session_id'], messages=state['messages'])

    response:PlannerAgentState = await planner_agent.ainvoke(input=initial_state, config=get_config(state['session_id']))

    return {'intent':response['intent'], 'intent_reason':response['reasoning'], 'resolved_user_question':response['resolved_question']}


@traceable(name="sql_agent_fn")
async def sql_agent_node(state:ParentWorkflowState):
    messages = state['messages']

    initial_state = SQLAgentState(
        session_id = state['session_id'],
        schema_context = state['schema_context'],
        dataset_id = state['dataset_id'],
        user_question = str(messages[-1].content),
        user_question_explanation = state['resolved_user_question'],
        data_source = state['data_source'],
        sql_validation = None,
        retries_count = 0,
        max_retries = 2
    )

    result:SQLAgentState = await sql_agent.ainvoke(initial_state,config=get_config(state['session_id']))

    return {
        'main_sql_result': result.get('main_sql_result'),
        'kpi_sql_result': result.get('kpi_sql_result'),
        'sql_explanation': result.get('explanation'),
        'sql_execution_error': result.get('execution_error')
    }


@traceable(name="analytics_agent_fn")
async def analytics_agent_node(state:ParentWorkflowState):
    initial_state = AnalyticsAgentState(
        session_id = state['session_id'],
        data_source = state['data_source'],
        main_sql_result = state['main_sql_result'],
        kpi_sql_result = state['kpi_sql_result'],
        messages = state['messages'],
        sql_explanation = state['sql_explanation'],
        resolved_user_question = state['resolved_user_question']
    )

    result:AnalyticsAgentState = await analytics_agent.ainvoke(initial_state,config=get_config(state['session_id']))

    return {
        'analytics_title': result['analytics_title'],
        'analytics_summary': result['analytics_summary'],
        'business_recommendations': result['business_recommendations'],
        'chart_config': result['chart_config'],
        'insight_focus': result['insight_focus'],
        'kpis': result['kpis'],
        'follow_up_questions': result['follow_up_questions'],
        'analytics_execution_error': result.get('execution_error'),
        'messages': result['messages'],
    }


@traceable(name="general_query_agent_fn")
async def general_query_agent_node(state:ParentWorkflowState):
    initial_state = QueryAgentState(
        session_id = state['session_id'],
        messages = state['messages'],
        intent = state['intent'],
        intent_reason = state['intent_reason'],
        resolved_user_question = state['resolved_user_question']
    )

    config = get_config(state['session_id'])
    result:QueryAgentState = await query_agent.ainvoke(initial_state,config)

    return { 'messages':result['messages'], 'follow_up_questions':result['follow_up_questions'] }


@traceable(name="trim_messages_fn")
async def trim_messages_node(state:ParentWorkflowState):
    messages = state["messages"]
    messages_to_remove = messages[:-6]

    return { "messages": [ RemoveMessage(id=msg.id) for msg in messages_to_remove ]}


@traceable(name="sql_failure_in_parent_workflow")
async def sql_err_node(state:ParentWorkflowState):
    sql_execution_err = state.get('sql_execution_error')
    return { 'messages':[AIMessage(content=sql_execution_err)], 'follow_up_questions':None }