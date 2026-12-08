"""Your personal AI assistant.

Run it from the terminal:
    streamlit run streamlit_app.py
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv
from assistant import SYSTEM_PROMPT

# ---------- Part 1: the personality ----------
TITLE = "WordBuddy"

# ---------- Settings ----------
load_dotenv()
MODEL = os.environ.get("LLM_MODEL", "google/gemma-4-26b-a4b-it:floor")
MAX_REPLY_TOKENS = 300
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
if not API_KEY:
    st.error("Missing API key. Run 'python setup_check.py' first.")
    st.stop()

client = openai.OpenAI(
    base_url=os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1"),
    api_key=API_KEY,
)

st.title(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("Reset chat"):
    st.session_state.messages = []
    st.rerun()

for message in st.session_state.messages:
    st.chat_message(message["role"]).markdown(message["content"].replace("\n", "  \n"))

messages_sent = len([m for m in st.session_state.messages if m["role"] == "user"])
if messages_sent >= MAX_MESSAGES:
    st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
user_text = st.chat_input("Say something")
if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.chat_message("user").write(user_text)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages,
            max_tokens=MAX_REPLY_TOKENS,
        )
        reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    except openai.APIError as error:
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        st.error(f"Couldn't get a reply from the model: {error}")
        st.stop()

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").markdown(reply.replace("\n", "  \n"))
