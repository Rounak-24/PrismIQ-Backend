from langsmith import traceable
from app.agents.llm.openai_llm import openai
from app.agents.sql_agent.models.output_schemas import SQLGenerationOutput, SQLValidationOutput
from app.agents.sql_agent.prompts.sql_generation_prompt import SQL_GENERATION_PROMPT
from app.agents.sql_agent.prompts.sql_validation_prompt import VALIDATION_PROMPT
from app.agents.sql_agent.utils.state import SQLAgentState
from langchain.messages import SystemMessage, HumanMessage

from app.services.dataset_services import execute_dataset_query, execute_sql_in_org_db


kpi_store = [
    "CTR",
    "Conversion_Rate",
    "CPC",
    "CPA",
    "ROAS",
    "CPM",
    "Total_Revenue",
    "Total_Spend",
    "Total_Conversions"
]

@traceable(name="generate_sql_fn")
async def generate_sql(state:SQLAgentState):
    sql_validation = state['sql_validation']

    user_prompt = f"""
        user question: {(state['user_question']+state['user_question_explanation']) if state['user_question_explanation'] else state['user_question']}
        schema_context: {state['schema_context']}
        kpi_context: {kpi_store}
    """

    retry_flag = False

    if sql_validation and (sql_validation.is_valid==False):
        retry_flag = True
        retry_context = f"""
        Your previous SQL query was rejected.

        Rejection reason: {sql_validation.reason}

        Generate a corrected SQL query.
        Ensure that it is a read-only SELECT query.
        """

        user_prompt = f"""
            user question: {(state['user_question']+state['user_question_explanation']) if state['user_question_explanation'] else state['user_question']}
            schema_context: {state['schema_context']}
            kpi_context: {kpi_store}
            {retry_context}
        """

    response:SQLGenerationOutput = await openai.with_structured_output(SQLGenerationOutput).ainvoke([
        SystemMessage(content=SQL_GENERATION_PROMPT), HumanMessage(content=user_prompt)
    ])

    return { 
        'main_sql':response.main_sql, 
        'kpi_sql':response.kpi_sql, 
        'explanation':response.explanation,
        'retries_count': state["retries_count"] + (1 if retry_flag else 0)
    }


@traceable(name="validate_sql_fn")
async def validate_sql(state:SQLAgentState):
    user_prompt = f"Validate the following SQLs:\n{state['main_sql']}\n{state['kpi_sql']}\nSchema context:\n{state['schema_context']}"

    response:SQLValidationOutput = await openai.with_structured_output(SQLValidationOutput).ainvoke([
        SystemMessage(content=VALIDATION_PROMPT),
        HumanMessage(content=user_prompt)
    ])

    return { 'sql_validation':response }


@traceable(name="execute_sql_fn")
async def execute_sql(state:SQLAgentState):
    data_source = state['data_source']
    dataset_id = state['dataset_id']

    main_sql = state['main_sql']
    kpi_sql = state['kpi_sql']

    main_sql_result = None
    kpi_sql_result = None

    match data_source:
        case 'uploaded_dataset':
            if (main_sql and kpi_sql and main_sql==kpi_sql):
                main_sql_result = await execute_dataset_query(dataset_id,main_sql)
                kpi_sql_result = main_sql_result

            if main_sql : main_sql_result =  await execute_dataset_query(dataset_id,main_sql)
            if kpi_sql : kpi_sql_result = await execute_dataset_query(dataset_id,kpi_sql)

        case 'workspace':
            if (main_sql and kpi_sql and main_sql==kpi_sql):
                main_sql_result = await execute_sql_in_org_db(main_sql)
                kpi_sql_result = main_sql_result
                
            if main_sql : main_sql_result =  await execute_sql_in_org_db(main_sql)
            if kpi_sql : kpi_sql_result = await execute_sql_in_org_db(kpi_sql)

    return { 'main_sql_result': main_sql_result, 'kpi_sql_result': kpi_sql_result }


async def failure_node(state:SQLAgentState):
    return { 'execution_error': f'SQL generation has been failed.The generated SQL failed validation after the maximum retry attempts.\nReason:{state['sql_validation'].reason}'}