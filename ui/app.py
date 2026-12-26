
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.agent import PaperMateAgent


st.set_page_config(
    page_title="PaperMate AI",
    page_icon="📚",
    layout="centered"
)


st.markdown("""
<style>
    .stApp {
        background-color: #F7F9FC;
    }

    [data-testid="stSidebar"] {
        background-color: #EDF2F8;
    }

    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #172B4D;
        text-align: center;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748B;
        text-align: center;
        font-size: 15px;
        margin-bottom: 35px;
    }

    .welcome-box {
        background-color: white;
        padding: 25px;
        border-radius: 15px;
        border: 1px solid #E2E8F0;
        margin-top: 20px;
        margin-bottom: 20px;
    }

    .welcome-box h3 {
        color: #172B4D;
    }

    .welcome-box p {
        color: #64748B;
    }

    div.stButton > button {
        border-radius: 9px;
        border: 1px solid #CBD5E1;
    }

    [data-testid="stChatMessage"] {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


if "agent" not in st.session_state:
    st.session_state.agent = PaperMateAgent()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


with st.sidebar:
    st.markdown("## 📚 PaperMate AI")

    st.caption("Your Academic Research Assistant")

    st.divider()

    st.markdown("### قابلیت‌ها")

    st.markdown("""
    🔎 **Search Papers**

    جست‌وجوی مقالات علمی

    📝 **Summarize Papers**

    خلاصه‌سازی مقالات

    ⚖️ **Compare Papers**

    مقایسه مقالات پژوهشی
    """)

    st.divider()

    if st.button("🗑️ گفت‌وگوی جدید", use_container_width=True):
        st.session_state.agent = PaperMateAgent()
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    st.caption("PaperMate AI | Version 1.0")


st.markdown(
    '<div class="main-title">📚 PaperMate AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Intelligent Academic Research Assistant</div>',
    unsafe_allow_html=True
)


if not st.session_state.chat_history:

    st.markdown("""
    <div class="welcome-box">
        <h3>Welcome to PaperMate!</h3>
        <p>
            Your research assistant for discovering,
            understanding and comparing academic papers.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### با PaperMate چه کارهایی می‌تونی انجام بدی؟")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("🔎 **Search**")
        st.caption("پیدا کردن مقالات مرتبط")

    with col2:
        st.markdown("📝 **Summarize**")
        st.caption("خلاصه‌سازی پژوهش‌ها")

    with col3:
        st.markdown("⚖️ **Compare**")
        st.caption("مقایسه روش‌ها و نتایج")


for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


user_input = st.chat_input(
    "از PaperMate درباره مقالات علمی سؤال کن..."
)


if user_input:

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("PaperMate is thinking..."):

            try:
                response = st.session_state.agent.chat(user_input)

            except Exception as error:
                response = f"An error occurred: {str(error)}"

        st.markdown(response)

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response
    })
