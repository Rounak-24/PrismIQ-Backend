from app.agents.sql_agent.utils.state import SQLAgentState


def route_after_sql_validation(state:SQLAgentState):
    retries_count = state['retries_count']
    max_retries = state['max_retries']

    if(retries_count==max_retries): return 'failure_node'
    
    is_valid = state['sql_validation'].is_valid

    if(is_valid==True) : return 'execute_sql'
    else: return 'generate_sql'