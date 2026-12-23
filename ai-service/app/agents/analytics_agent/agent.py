from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from app.agents.analytics_agent.utils.nodes import analytics_node
from app.agents.analytics_agent.utils.state import AnalyticsAgentState


agent_builder = StateGraph(AnalyticsAgentState)

agent_builder.add_node('analytics_node',analytics_node)

agent_builder.add_edge(START,'analytics_node')
agent_builder.add_edge('analytics_node',END)

checkpointer = MemorySaver()
analytics_agent = agent_builder.compile(checkpointer)