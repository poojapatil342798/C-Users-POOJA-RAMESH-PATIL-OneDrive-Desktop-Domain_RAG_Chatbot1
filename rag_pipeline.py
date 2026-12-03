
import os
from dotenv import load_dotenv
from groq import Groq

from vector_store import search_documents
from prompt import SYSTEM_PROMPT


# --------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_NAME = "openai/gpt-oss-120b"


# --------------------------------
# GENERATE ANSWER
# --------------------------------

def generate_answer(
    question,
    index,
    chunks,
    embedding_model,
    top_k=3
):
    """
    Generate an answer using retrieved PDF content.

    Returns:
        {
            "answer": AI-generated answer,
            "sources": retrieved source details
        }
    """

    # Validate API key

    if not GROQ_API_KEY:

        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Please check your .env file."
        )

    # Validate question

    if not question or not question.strip():

        raise ValueError(
            "Please enter a valid question."
        )

    # Validate knowledge base

    if index is None or not chunks or embedding_model is None:

        raise ValueError(
            "Knowledge base is not ready. "
            "Please upload and process PDF documents."
        )

    # --------------------------------
    # STEP 1: RETRIEVE RELEVANT CHUNKS
    # --------------------------------

    results = search_documents(
        question,
        index,
        chunks,
        embedding_model,
        top_k=top_k
    )

    if not results:

        return {
            "answer": (
                "The answer is not available "
                "in the uploaded documents."
            ),
            "sources": []
        }

    # --------------------------------
    # STEP 2: PREPARE CONTEXT AND SOURCES
    # --------------------------------

    context_parts = []
    formatted_sources = []

    for result in results:

        source_name = result.get(
            "source",
            result.get("filename", "Unknown file")
        )

        page_number = result.get(
            "page",
            "Unknown page"
        )

        retrieved_text = result.get(
            "text",
            ""
        )

        similarity_score = result.get(
            "similarity_score",
            result.get("score")
        )

        if not retrieved_text:
            continue

        context_parts.append(
            f"""
Source: {source_name}
Page: {page_number}

Content:
{retrieved_text}
"""
        )

        formatted_sources.append({
            "source": source_name,
            "filename": source_name,
            "page": page_number,
            "text": retrieved_text,
            "similarity_score": similarity_score
        })

    if not context_parts:

        return {
            "answer": (
                "No readable information was retrieved "
                "from the uploaded documents."
            ),
            "sources": []
        }

    context = "\n\n".join(context_parts)

    # --------------------------------
    # STEP 3: CREATE FINAL PROMPT
    # --------------------------------

    final_prompt = SYSTEM_PROMPT.format(
        context=context,
        question=question
    )

    # --------------------------------
    # STEP 4: CONNECT TO GROQ
    # --------------------------------

    client = Groq(
        api_key=GROQ_API_KEY
    )

    # --------------------------------
    # STEP 5: GENERATE ANSWER
    # --------------------------------

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": final_prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    if not answer or not answer.strip():

        answer = (
            "No answer was generated. "
            "Please try asking the question again."
        )

    # --------------------------------
    # STEP 6: RETURN ANSWER AND SOURCES
    # --------------------------------

    return {
        "answer": answer.strip(),
        "sources": formatted_sources
    }
