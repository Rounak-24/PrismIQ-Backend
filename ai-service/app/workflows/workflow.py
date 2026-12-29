from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain.messages import HumanMessage

from app.models.workflow_data_models import Initworkflow, WorkflowResponse
from app.workflows.utils.edge_fns import route_after_planner, route_after_sql_node
from app.workflows.utils.nodes import analytics_agent_node, general_query_agent_node, planner_agent_node, sql_agent_node, sql_err_node, trim_messages_node
from app.workflows.utils.state import ParentWorkflowState


workflow_builder = StateGraph(ParentWorkflowState)

workflow_builder.add_node('planner_node', planner_agent_node)
workflow_builder.add_node('sql_node', sql_agent_node)
workflow_builder.add_node('general_query_node', general_query_agent_node)
workflow_builder.add_node('analytics_node', analytics_agent_node)
workflow_builder.add_node('sql_err_node', sql_err_node)
workflow_builder.add_node('trim_messages_node', trim_messages_node)

workflow_builder.add_edge(START, 'planner_node')

workflow_builder.add_conditional_edges('planner_node', route_after_planner, ['sql_node','general_query_node'])

workflow_builder.add_conditional_edges('sql_node', route_after_sql_node, ['analytics_node', 'sql_err_node'])
workflow_builder.add_edge('general_query_node', 'trim_messages_node')
workflow_builder.add_edge('analytics_node', 'trim_messages_node')
workflow_builder.add_edge('sql_err_node', 'trim_messages_node')
workflow_builder.add_edge('trim_messages_node', END)


checkpointer = MemorySaver()
workflow = workflow_builder.compile(checkpointer=checkpointer)


async def run_workflow(data:Initworkflow)-> WorkflowResponse:
    initial_state = ParentWorkflowState(
        session_id = data.session_id,
        data_source = data.data_source,
        dataset_id = data.dataset_id,
        schema_context = data.schema_context,
        messages = [HumanMessage(content=data.user_message)]
    )

    config = { "configurable":{"thread_id": data.session_id} }
    result:ParentWorkflowState = await workflow.ainvoke(initial_state, config)

    return WorkflowResponse(
        message = result.get('messages', [])[-1].content,
        session_id = result.get('session_id'),

        analytics_title = result.get('analytics_title'),
        analytics_summary = result.get('analytics_summary'),
        business_recommendations = result.get('business_recommendations'),
        kpis = result.get('kpis'),
        chart_config = result.get('chart_config'),
        insight_focus = result.get('insight_focus'),

        follow_up_questions = result.get('follow_up_questions'),

        main_sql_result = result.get('main_sql_result'),
        kpi_sql_result = result.get('kpi_sql_result')
    )