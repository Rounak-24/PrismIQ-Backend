from langsmith import traceable
from app.agents.llm.openai_llm import openai
from app.agents.planner_agent.models.planner_output_schema import PlannerOutputSchema
from app.agents.planner_agent.prompts.planner_prompt import PLANNER_PROMPT
from app.agents.planner_agent.utils.state import PlannerAgentState
from langchain.messages import SystemMessage, HumanMessage


@traceable(name="planner_node_fn")
async def planner_node(state:PlannerAgentState):
    response:PlannerOutputSchema = await openai.with_structured_output(PlannerOutputSchema).ainvoke([
        SystemMessage(content=PLANNER_PROMPT),
        HumanMessage(content=state['input'])
    ])

    return { 'intent':response.intent, 'reasoning':response.reasoning , 'resolved_question':response.resolved_question}