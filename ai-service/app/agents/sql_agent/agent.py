from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from app.agents.sql_agent.utils.edge_fns import route_after_sql_validation
from app.agents.sql_agent.utils.nodes import execute_sql, failure_node, generate_sql, validate_sql
from app.agents.sql_agent.utils.state import SQLAgentState


graph_builder = StateGraph(SQLAgentState)

graph_builder.add_node('generate_sql',generate_sql)
graph_builder.add_node('validate_sql',validate_sql)
graph_builder.add_node('execute_sql',execute_sql)
graph_builder.add_node('failure_node',failure_node)

graph_builder.add_edge(START,'generate_sql')
graph_builder.add_edge('generate_sql','validate_sql')

graph_builder.add_conditional_edges('validate_sql', route_after_sql_validation)

graph_builder.add_edge('execute_sql',END)
graph_builder.add_edge('failure_node', END)


checkpointer = MemorySaver()

sql_agent = graph_builder.compile(checkpointer=checkpointer)