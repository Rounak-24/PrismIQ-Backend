from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from app.agents.query_agent.utils.nodes import answer_node
from app.agents.query_agent.utils.state import QueryAgentState


agent_builder = StateGraph(QueryAgentState)

agent_builder.add_node('answer_node', answer_node)

agent_builder.add_edge(START,'answer_node')
agent_builder.add_edge('answer_node',END)

checkpointer = MemorySaver()

query_agent = agent_builder.compile(checkpointer)