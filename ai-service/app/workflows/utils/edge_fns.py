from app.workflows.utils.state import ParentWorkflowState


def route_after_planner(state:ParentWorkflowState):
    if (state['intent']=='sql'): return 'sql_node'
    else: return 'general_query_node' 


def route_after_sql_node(state:ParentWorkflowState):
    if (state.get('sql_execution_error')): return 'sql_err_node'
    else: return 'analytics_node'