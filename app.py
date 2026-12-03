
import streamlit as st
import pandas as pd
import time
from pathlib import Path
from dotenv import load_dotenv

from document_loader import extract_text_from_multiple_pdfs
from text_chunker import create_text_chunks
from vector_store import create_vector_store
from rag_pipeline import generate_answer
from report_generator import generate_pdf_report

load_dotenv()

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Domain-Specific RAG Chatbot",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Domain-Specific RAG Chatbot")

st.write(
    "Upload PDF documents and ask questions. "
    "Get AI-generated answers based on your uploaded documents."
)

st.divider()


# --------------------------------
# SESSION STATE
# --------------------------------

defaults = {
    "index": None,
    "chunks": None,
    "embedding_model": None,
    "chat_history": [],
    "total_pdfs": 0,
    "total_pages": 0,
    "total_chunks": 0,
    "document_names": [],
    "response_times": [],
    "question_times": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------
# HELPER FUNCTIONS
# --------------------------------

def get_question_count():

    return sum(
        1 for message in st.session_state.chat_history
        if message["role"] == "user"
    )


def clear_chat():

    st.session_state.chat_history = []
    st.session_state.response_times = []
    st.session_state.question_times = []


def reset_knowledge_base():

    st.session_state.index = None
    st.session_state.chunks = None
    st.session_state.embedding_model = None
    st.session_state.total_pdfs = 0
    st.session_state.total_pages = 0
    st.session_state.total_chunks = 0
    st.session_state.document_names = []

    clear_chat()


def display_sources(sources):

    if not sources:
        st.info("No retrieved sources available.")
        return

    for number, source in enumerate(sources, start=1):

        source_name = source.get(
            "source",
            source.get("filename", "Unknown file")
        )

        page_number = source.get("page", "Unknown page")
        retrieved_text = source.get("text", "No text available.")

        score = source.get(
            "similarity_score",
            source.get("score")
        )

        st.markdown(f"### 📄 Source {number}")
        st.write(f"**File:** {source_name}")
        st.write(f"**Page:** {page_number}")

        if score is not None:
            st.write(f"**Similarity Score:** {float(score):.3f}")

        st.write("**Retrieved Text:**")
        st.text(retrieved_text)
        st.divider()


# --------------------------------
# CHAT EXPORT FUNCTION
# --------------------------------

def export_chat_history():

    if not st.session_state.chat_history:
        return None

    export_text = "DOMAIN-SPECIFIC RAG CHATBOT\n"
    export_text += "=" * 45 + "\n\n"

    for message in st.session_state.chat_history:

        if message["role"] == "user":

            export_text += "QUESTION:\n"
            export_text += message["content"] + "\n\n"

        elif message["role"] == "assistant":

            export_text += "ANSWER:\n"
            export_text += message["content"] + "\n"

            if "response_time" in message:

                export_text += (
                    f"Response Time: "
                    f"{message['response_time']:.2f} seconds\n"
                )

            sources = message.get("sources", [])

            if sources:

                export_text += "\nSOURCES:\n"

                for number, source in enumerate(sources, start=1):

                    filename = source.get(
                        "source",
                        source.get("filename", "Unknown file")
                    )

                    page = source.get("page", "Unknown page")

                    export_text += (
                        f"{number}. {filename} - Page {page}\n"
                    )

            export_text += "\n" + "-" * 45 + "\n\n"

    return export_text


# --------------------------------
# DOCUMENT REMOVAL FUNCTION
# --------------------------------

def remove_document(selected_document):

    remaining_chunks = [
        chunk
        for chunk in st.session_state.chunks
        if chunk.get(
            "source",
            chunk.get("filename", "")
        ) != selected_document
    ]

    if not remaining_chunks:

        reset_knowledge_base()
        return

    # Rebuild FAISS using remaining documents

    index, embedding_model = create_vector_store(
        remaining_chunks
    )

    st.session_state.chunks = remaining_chunks
    st.session_state.index = index
    st.session_state.embedding_model = embedding_model

    # Update document names

    remaining_names = list(dict.fromkeys(
        chunk.get(
            "source",
            chunk.get("filename", "Unknown")
        )
        for chunk in remaining_chunks
    ))

    st.session_state.document_names = remaining_names
    st.session_state.total_pdfs = len(remaining_names)

    # Update page and chunk counts

    unique_pages = {
        (
            chunk.get("source", chunk.get("filename", "")),
            chunk.get("page")
        )
        for chunk in remaining_chunks
    }

    st.session_state.total_pages = len(unique_pages)
    st.session_state.total_chunks = len(remaining_chunks)

    # Clear previous chat because it may refer to removed content

    clear_chat()


# --------------------------------
# LOAD EVALUATION REPORT
# --------------------------------

report_file = (
    Path(__file__).resolve().parent
    / "tests"
    / "evaluation_report.csv"
)

evaluation_df = pd.DataFrame()

if report_file.exists():

    try:
        evaluation_df = pd.read_csv(report_file)

    except Exception as error:
        st.warning(
            f"Could not load evaluation report: {error}"
        )


# --------------------------------
# SIDEBAR
# --------------------------------

with st.sidebar:

    st.header("📄 Upload Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "⚙️ Process Documents",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning("Please upload at least one PDF.")

        else:

            try:

                with st.spinner("Extracting PDF text..."):

                    for file in uploaded_files:
                        file.seek(0)

                    documents = extract_text_from_multiple_pdfs(
                        uploaded_files
                    )

                if not documents:

                    st.error(
                        "No readable text found in uploaded PDFs."
                    )

                else:

                    with st.spinner("Creating text chunks..."):

                        chunks = create_text_chunks(documents)

                    if not chunks:

                        st.error("No text chunks were created.")

                    else:

                        with st.spinner(
                            "Building FAISS vector database..."
                        ):

                            index, embedding_model = create_vector_store(
                                chunks
                            )

                        # Save new knowledge base

                        st.session_state.index = index
                        st.session_state.chunks = chunks
                        st.session_state.embedding_model = embedding_model

                        # Get actual document names from extracted chunks

                        document_names = list(dict.fromkeys(
                            chunk.get(
                                "source",
                                chunk.get("filename", "Unknown")
                            )
                            for chunk in chunks
                        ))

                        st.session_state.document_names = document_names
                        st.session_state.total_pdfs = len(document_names)

                        unique_pages = {
                            (
                                chunk.get(
                                    "source",
                                    chunk.get("filename", "")
                                ),
                                chunk.get("page")
                            )
                            for chunk in chunks
                        }

                        st.session_state.total_pages = len(unique_pages)
                        st.session_state.total_chunks = len(chunks)

                        clear_chat()

                        st.success(
                            "Documents processed successfully!"
                        )

                        st.rerun()

            except Exception as error:

                st.error(
                    f"Document processing failed: {error}"
                )

    st.divider()

    # KNOWLEDGE BASE STATUS

    if st.session_state.index is not None:

        st.success("Knowledge base is ready!")

        # REMOVE INDIVIDUAL PDF

        st.subheader("🗑️ Remove Individual PDF")

        if st.session_state.document_names:

            selected_document = st.selectbox(
                "Select a PDF to remove",
                st.session_state.document_names,
                key="remove_document_select"
            )

            if st.button(
                "❌ Remove Selected PDF",
                use_container_width=True
            ):

                try:

                    with st.spinner(
                        "Removing PDF and rebuilding FAISS..."
                    ):

                        remove_document(selected_document)

                    st.success(
                        f"Successfully removed {selected_document}!"
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Could not remove document: {error}"
                    )

    else:

        st.info("Upload and process PDFs to begin.")

    st.divider()

    # CHAT MANAGEMENT

    st.header("💬 Chat Management")

    st.metric(
        "Total Questions",
        get_question_count()
    )

    if st.button(
        "🆕 Start New Chat",
        use_container_width=True
    ):

        clear_chat()
        st.rerun()

    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True
    ):

        clear_chat()
        st.rerun()

    st.divider()

    # CHAT EXPORT

    st.subheader("📥 Export Conversation")

    chat_text = export_chat_history()

    if chat_text:

        st.download_button(
            label="⬇️ Download Chat History",
            data=chat_text,
            file_name="RAG_Chat_History.txt",
            mime="text/plain",
            use_container_width=True
        )

    else:

        st.info(
            "Ask a question to enable chat download."
        )

    st.divider()

    # PDF PROJECT REPORT

    st.subheader("📊 Project Report")

    try:

        pdf_report = generate_pdf_report(
            document_names=st.session_state.document_names,
            total_pages=st.session_state.total_pages,
            total_chunks=st.session_state.total_chunks,
            chat_history=st.session_state.chat_history,
            response_times=st.session_state.response_times,
            evaluation_df=evaluation_df
        )

        st.download_button(
            label="📥 Download Project Report (PDF)",
            data=pdf_report,
            file_name="Domain_RAG_Chatbot_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as error:

        st.error(
            f"PDF report generation failed: {error}"
        )

    st.divider()

    # RESET KNOWLEDGE BASE

    st.subheader("🔄 Knowledge Base Management")

    if st.button(
        "🗑️ Reset Knowledge Base",
        use_container_width=True,
        type="secondary"
    ):

        reset_knowledge_base()
        st.rerun()


# --------------------------------
# DOCUMENT ANALYTICS DASHBOARD
# --------------------------------

st.header("📊 Document Analytics Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "PDF Documents",
    st.session_state.total_pdfs
)

col2.metric(
    "Total Pages",
    st.session_state.total_pages
)

col3.metric(
    "Text Chunks",
    st.session_state.total_chunks
)

col4.metric(
    "Questions Asked",
    get_question_count()
)

st.divider()


# --------------------------------
# RAG EVALUATION DASHBOARD
# --------------------------------

st.header("📈 RAG Model Evaluation")

required_columns = {
    "status",
    "question",
    "expected_keyword",
    "retrieved_sources"
}

if (
    not evaluation_df.empty
    and required_columns.issubset(evaluation_df.columns)
):

    total = len(evaluation_df)

    passed = (
        evaluation_df["status"].astype(str).str.upper() == "PASS"
    ).sum()

    failed = total - passed

    success_rate = (
        passed / total * 100
        if total > 0 else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Questions", total)
    col2.metric("Successful", int(passed))
    col3.metric("Failed", int(failed))
    col4.metric("Success Rate", f"{success_rate:.2f}%")

    st.subheader("📋 Evaluation Test Results")

    st.dataframe(
        evaluation_df,
        use_container_width=True,
        hide_index=True
    )

elif evaluation_df.empty:

    st.info(
        "Run `python -m tests.evaluate` "
        "to generate the evaluation report."
    )

else:

    st.warning(
        "The evaluation report has an invalid format."
    )

st.divider()


# --------------------------------
# CHAT PERFORMANCE ANALYTICS
# --------------------------------

st.header("⚡ Chat Performance Analytics")

response_times = st.session_state.response_times

average_time = (
    sum(response_times) / len(response_times)
    if response_times else 0
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Questions Answered",
    len(response_times)
)

col2.metric(
    "Average Response Time",
    f"{average_time:.2f} sec"
)

col3.metric(
    "Fastest Response",
    f"{min(response_times):.2f} sec"
    if response_times else "N/A"
)

if response_times:

    performance_df = pd.DataFrame({

        "Question Number": range(
            1,
            len(response_times) + 1
        ),

        "Response Time (seconds)": response_times

    })

    st.subheader("📊 Response Time Chart")

    st.line_chart(
        performance_df.set_index("Question Number")
    )

    st.subheader("📋 Response Time Details")

    st.dataframe(
        performance_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "Ask questions to generate response-time analytics."
    )

st.divider()


# --------------------------------
# UPLOADED DOCUMENT DETAILS
# --------------------------------

st.subheader("📁 Uploaded PDF Documents")

if st.session_state.document_names:

    for number, filename in enumerate(
        st.session_state.document_names,
        start=1
    ):

        st.write(
            f"{number}. 📄 {filename}"
        )

else:

    st.info(
        "No documents have been processed yet."
    )

st.divider()


# --------------------------------
# CHAT SECTION
# --------------------------------

st.header("💬 Ask Your Questions")

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if "response_time" in message:

                st.caption(
                    f"⏱️ Response time: "
                    f"{message['response_time']:.2f} seconds"
                )

            sources = message.get("sources", [])

            with st.expander(
                "📚 View Retrieved Sources"
            ):

                display_sources(sources)


# --------------------------------
# CHAT INPUT
# --------------------------------

question = st.chat_input(
    "Ask something about your uploaded PDF..."
)

if question:

    if st.session_state.index is None:

        st.warning(
            "Please upload and process a PDF first."
        )

    else:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        try:

            with st.spinner(
                "Searching documents and generating answer..."
            ):

                start_time = time.perf_counter()

                result = generate_answer(
                    question,
                    st.session_state.index,
                    st.session_state.chunks,
                    st.session_state.embedding_model
                )

                response_time = (
                    time.perf_counter() - start_time
                )

            if not isinstance(result, dict):

                raise TypeError(
                    "generate_answer must return a dictionary."
                )

            answer = result.get(
                "answer",
                "No answer was generated."
            )

            sources = result.get("sources", [])

            if not isinstance(sources, list):
                sources = []

            st.session_state.response_times.append(
                response_time
            )

            st.session_state.question_times.append(
                time.strftime("%H:%M:%S")
            )

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "response_time": response_time
            })

            st.rerun()

        except Exception as error:

            st.error(
                f"Answer generation failed: {error}"
            )

            if (
                st.session_state.chat_history
                and st.session_state.chat_history[-1]["role"] == "user"
            ):

                st.session_state.chat_history.pop()
