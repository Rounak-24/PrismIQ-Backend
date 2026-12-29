from langsmith import traceable
from langchain.messages import AIMessage, SystemMessage, HumanMessage
from app.agents.llm.openai_llm import openai
from app.agents.query_agent.models.output_schema import QueryAgentOutputSchema
from app.agents.query_agent.utils.state import QueryAgentState


@traceable(name="answer_query_node")
async def answer_node(state:QueryAgentState):
    response:QueryAgentOutputSchema = await openai.with_structured_output(QueryAgentOutputSchema).ainvoke([
        SystemMessage("""You are an Marketing and Analytics Agent.
        You answer users query related to marketing or analytics.
        You always generate relevant follow-up questions that allow the user to explore the current conversation subject further.

        You will get the user question, useres intent, intent reasoning, conversation history(if available).
        If users intent is ambiguous politely tell user why it is and what the user have to clear. 
        If the user wants to write, update or delete any data then politely response that these operations are not posibble.

        Generate the answer in the given structured format.
        Set the answer in the 'answer' filed.
        Suggest follow-up questions to user, set the follow-up questions in 'follow_up_questions' filed. 
        """),
        *state['messages'],
        HumanMessage(content=f"""
            user question: {state['messages'][-1].content},
            Resolved user question: {state['resolved_user_question']},
            user intent: {state['intent']},
            intent reasoning: {state['intent_reason']},
        """)
    ])

    return {'messages':[AIMessage(content=response.answer)], 'follow_up_questions':response.follow_up_questions}