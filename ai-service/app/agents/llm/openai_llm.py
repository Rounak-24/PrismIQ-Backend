from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
load_dotenv()

openai = ChatOpenAI(
    model = 'gpt-6-luna',
    api_key = os.getenv('OPENAI_API_KEY')
)