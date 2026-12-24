from pypdf import PdfReader
import os
from ddgs import DDGS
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
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d1b, #111a2e);
    color: white;
}
h1 {
    color: #00e5ff !important;
}
.stButton button {
    background: #00bcd4;
    color: black;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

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
                    # PDF CHAT
st.sidebar.title("📄 Chat with PDF")

uploaded_pdf = st.sidebar.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_pdf:
    try:
        reader = PdfReader(uploaded_pdf)
        pdf_text = ""

        for page in reader.pages:
            pdf_text += page.extract_text() or ""

        st.session_state["pdf_text"] = pdf_text
        st.sidebar.success("PDF uploaded successfully!")

    except Exception as e:
        st.sidebar.error(f"PDF Error: {e}")

if st.session_state.get("pdf_text"):
    pdf_question = st.text_input("Ask something about your PDF")

    if st.button("Ask PDF"):
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "Answer using this PDF content:\n" +
                    st.session_state["pdf_text"][:12000]
                },
                {"role": "user", "content": pdf_question}
            ]
        )

        st.write(response.choices[0].message.content)
       # LIVE WEB SEARCH
st.sidebar.title("🌐 Live Web Search")

search_query = st.sidebar.text_input("What do you want to search?")

if st.sidebar.button("Search Web"):
    if search_query.strip():
        try:
            with st.spinner("Searching the web..."):
                with DDGS() as ddgs:
                    results = list(
                        ddgs.text(search_query, max_results=5)
                    )

            if results:
                st.subheader("🌐 Search Results")

                for result in results:
                    st.markdown(f"### {result.get('title', 'Result')}")
                    st.write(result.get('body', ''))
                    st.markdown(result.get('href', ''))
                    st.divider()
            else:
                st.warning("No results found. Try another search.")

        except Exception as e:
            st.error(f"Search Error: {e}")
    else:
        st.warning("Enter a search query.")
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
