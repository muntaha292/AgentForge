import os
import pyttsx3
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from src/.env
load_dotenv(
    os.path.join(os.path.dirname(__file__), ".env"),
    override=True
)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in src/.env")

print("API KEY LOADED: True")

# Groq connection``
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Voice engine
speaker = pyttsx3.init()
speaker.setProperty("rate", 160)


def ask_llm(user_message):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You are AgentForge. Always answer in 2-3 short sentences. Be clear and simple."
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    )

    return response.choices[0].message.content


def text_to_speech(text):
    speaker.say(text)
    speaker.runAndWait()


if __name__ == "__main__":

    print("\n===== AGENTFORGE AI =====")
    print("Type exit to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower().strip() == "exit":
            print("Goodbye!")
            break

        if not user_input.strip():
            continue

        try:
            answer = ask_llm(user_input)
            print("\nAgentForge:", answer)
            text_to_speech(answer)

        except Exception as e:
            print("Error:", e)
