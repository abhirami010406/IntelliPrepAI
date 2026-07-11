import streamlit as st
import json
from openai import OpenAI
from difflib import get_close_matches

# ----------------------------
# OpenRouter Configuration
# ----------------------------
client = OpenAI(
    api_key=st.secrets["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1"
)

MODEL = "openrouter/auto"

# ----------------------------
# Load JSON
# ----------------------------
with open("IntelliPrep AI.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    st.write(data[22])

# ----------------------------
# Search Knowledge Base
# ----------------------------
def search_knowledge_base(user_question):
    user_words = set(user_question.lower().replace("?", "").split())

    best_match = None
    best_score = 0

    for item in data:
        question_words = set(item["Question"].lower().replace("?", "").split())

        score = len(user_words.intersection(question_words))

        if score > best_score:
            best_score = score
            best_match = item

    if best_score >= 2:
        return best_match

    return None
    # Keyword search
    user_words = user_question.lower().split()

    best_item = None
    best_score = 0

    for item in data:

        question = item["Question"].lower()

        score = 0

        for word in user_words:
            if len(word) > 3 and word in question:
                score += 1

        if score > best_score:
            best_score = score
            best_item = item

    if best_score > 0:
        return best_item

    return None


# ----------------------------
# AI Function
# ----------------------------
def ask_ai(user_question):

    result = search_knowledge_base(user_question)

    if result is None:
        return "Sorry, I don't have enough information."

    return result["Answer"]

    prompt = f"""
You are IntelliPrep AI.

Use ONLY this information.

Question:
{result['Question']}

Answer:
{result['Answer']}

Category:
{result['Category']}

Difficulty:
{result['Difficulty']}

Do not add anything extra.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role":"system",
                "content":prompt
            },
            {
                "role":"user",
                "content":user_question
            }
        ],
        temperature=0,
        max_tokens=300
    )

    return response.choices[0].message.content
# ----------------------------
# Streamlit UI
# ----------------------------

st.set_page_config(
    page_title="🤖 IntelliPrep AI",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 IntelliPrep AI")
st.write("Your AI Interview Preparation Assistant")

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Clear Chat
if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_question = st.chat_input("Ask your interview question...")

if user_question:

    # User message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    with st.chat_message("user"):
        st.markdown(user_question)

    # AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            answer = ask_ai(user_question)

            st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )

# Sidebar
st.sidebar.markdown("---")
st.sidebar.write("### 📚 Knowledge Base")
st.sidebar.write(f"Questions Loaded: *{len(data)}*")

st.sidebar.markdown("---")
st.sidebar.write("Built with ❤️ using")
st.sidebar.write("- Python")
st.sidebar.write("- Streamlit")
st.sidebar.write("- OpenRouter")
st.sidebar.write("- JSON")