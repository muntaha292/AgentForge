from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

def ask_llm(user_message):

    response = client.responses.create(
        model="gpt-5.5",
        instructions="You are AgentForge, a helpful AI assistant. Reply naturally.",
        input=user_message
    )

    return response.output_text

