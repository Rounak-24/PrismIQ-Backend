from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from app.agents.planner_agent.utils.nodes import planner_node
from app.agents.planner_agent.utils.state import PlannerAgentState


agent_builder = StateGraph(PlannerAgentState)

agent_builder.add_node('planner_node', planner_node)

agent_builder.add_edge(START,'planner_node')
agent_builder.add_edge('planner_node',END)

checkpointer = MemorySaver()

planner_agent = agent_builder.compile(checkpointer)