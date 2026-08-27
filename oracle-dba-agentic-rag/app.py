import html

import streamlit as st
from dotenv import load_dotenv

from src.oracle_dba_rag.graph import run_question


load_dotenv()

st.set_page_config(
    page_title="Oracle DBA Agentic RAG",
    page_icon="DB",
    layout="wide",
)

st.markdown(
    """
<style>
.main-title {
    font-size: 38px;
    font-weight: 700;
    color: #b91c1c;
}
.subtitle {
    font-size: 18px;
    color: #374151;
}
.answer-box {
    background-color: #fff5f5;
    color: #111827;
    padding: 18px;
    border-radius: 8px;
    border: 2px solid #b91c1c;
    margin-top: 18px;
    font-size: 16px;
    line-height: 1.55;
}
.answer-box p {
    margin-bottom: 8px;
}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">Oracle DBA Agentic RAG</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Assistant for Oracle architecture, RMAN backup/recovery, tablespaces, datafiles and ASM.</div>',
    unsafe_allow_html=True,
)

st.sidebar.image("oracle dba.jpg", width="stretch")
st.sidebar.title("Oracle DBA Agentic RAG")
st.sidebar.write("Documents:")
st.sidebar.write("- Oracle architecture and administration")
st.sidebar.write("- Backup and recovery strategies")
st.sidebar.write("- Tablespaces, datafiles and ASM management")

question = st.text_input(
    "Ask an Oracle DBA question:",
    placeholder="Example: What is an Oracle instance?",
)

if st.button("Ask"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching the Oracle DBA document base..."):
            result = run_question(question)

        answer = result["answer"].replace("Answer:\n", "").strip()
        answer_html = html.escape(answer).replace("\n", "<br>")
        st.markdown(
            f'<div class="answer-box">{answer_html}</div>',
            unsafe_allow_html=True,
        )
