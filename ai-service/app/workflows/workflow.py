from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain.messages import HumanMessage

from app.models.workflow_data_models import Initworkflow, WorkflowResponse
from app.workflows.utils.edge_fns import route_after_planner, route_after_sql_node
from app.workflows.utils.nodes import analytics_agent_node, general_query_agent_node, planner_agent_node, sql_agent_node
from app.workflows.utils.state import ParentWorkflowState


workflow_builder = StateGraph(ParentWorkflowState)

workflow_builder.add_node('planner_node', planner_agent_node)
workflow_builder.add_node('sql_node', sql_agent_node)
workflow_builder.add_node('general_query_node', general_query_agent_node)
workflow_builder.add_node('analytics_node', analytics_agent_node)

workflow_builder.add_edge(START, 'planner_node')

workflow_builder.add_conditional_edges('planner_node', route_after_planner, ['sql_node','general_query_node'])

workflow_builder.add_conditional_edges('sql_node', route_after_sql_node, ['analytics_node', END])
workflow_builder.add_edge('general_query_node', END)
workflow_builder.add_edge('analytics_node', END)

checkpointer = MemorySaver()
workflow = workflow_builder.compile(checkpointer=checkpointer)


async def run_workflow(data:Initworkflow)-> WorkflowResponse:
    initial_state = ParentWorkflowState(
        session_id = data.session_id,
        messages = [HumanMessage(content=data.user_message)],
        intent = data.intent,
        intent_reason = data.intent_reason,
        resolved_sql_question = data.resolved_sql_question,
        sql_execution_error = False
    )

    config = { "configurable":{"thread_id": data.session_id} }
    result = await workflow.ainvoke(initial_state, config)

    return WorkflowResponse(
        message = result['messages'][-1].content if result['sql_execution_error'] or result['analytics_execution_error'] is None else None,
        session_id = result['session_id'],
        intent = result['intent'],
        intent_reason = result['intent_reason'],
        resolved_sql_question = result['resolved_sql_question'],
        confidence = result['confidence'],
        kpis = result['kpis'],
        chart_config = result['chart_config'],
        analytics_title = result['analytics_title'],
        insight_focus = result['insight_focus'],
        follow_up_questions = result['follow_up_questions'],
        sql_explanation = result['sql_explanation'],
        main_sql_result = result['main_sql_result'],
        kpi_sql_result = result['kpi_sql_result'],
        sql_execution_error = result['sql_execution_error'],
        analytics_execution_error = result['analytics_execution_error']
    )