
import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from text_to_speech import speak_text
from image_generator import generate_image

# Load API key
load_dotenv(Path(__file__).with_name(".env"))

api_key = os.getenv("GROQ_API_KEY")

st.set_page_config(
    page_title="AgentForge AI",
    page_icon="🤖"
)

st.title("🤖 AgentForge AI")
st.caption("Your personal AI assistant")

if not api_key:
    st.error("GROQ_API_KEY not found in src/.env")
    st.stop()

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Get AI response
prompt = st.chat_input("Ask AgentForge anything...")

if prompt:
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are AgentForge. Give short, clear answers."
                }
            ] + st.session_state.messages
        )

        answer = response.choices[0].message.content

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as e:
        st.error(f"AI Error: {e}")

# Display chat and voice buttons
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.write(message["content"])

        if message["role"] == "assistant":
            if st.button("🔊 Speak Answer", key=f"speak_{i}"):
                try:
                    speak_text(message["content"])
                    st.success("Speaking completed!")
                except Exception as e:
                    st.error(f"Voice Error: {e}")

# Image Generator
st.sidebar.title("🎨 Image Generator")

image_prompt = st.sidebar.text_input(
    "Describe your image"
)

if st.sidebar.button("Generate Image"):
    if image_prompt:
        try:
            with st.spinner("Generating image..."):
                generate_image(image_prompt)

            image_path = (
                Path(__file__).resolve().parent.parent
                / "generated_image.jpg"
            )

            if image_path.exists():
                st.sidebar.image(str(image_path))
                st.sidebar.success("Image generated!")

        except Exception as e:
            st.sidebar.error(f"Image Error: {e}")
    else:
        st.sidebar.warning("Enter an image description first.")
