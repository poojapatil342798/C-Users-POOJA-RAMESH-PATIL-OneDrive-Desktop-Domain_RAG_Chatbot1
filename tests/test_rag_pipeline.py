
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from document_loader import extract_text_from_pdf
from text_chunker import create_text_chunks
from vector_store import create_vector_store
from rag_pipeline import generate_answer


# Load PDF
pdf_path = BASE_DIR / "documents" / "sample.pdf"

print("Loading PDF...")
documents = extract_text_from_pdf(str(pdf_path))

# Create chunks
print("Creating chunks...")
chunks = create_text_chunks(documents)

# Create FAISS database
print("Creating vector database...")
index, embedding_model = create_vector_store(chunks)

# Ask a question
question = "What are the primary goals of a literature review?"

print("\nQuestion:", question)
print("\nGenerating AI answer...\n")

answer = generate_answer(
    question,
    index,
    chunks,
    embedding_model
)

print("=" * 60)
print("CHATBOT ANSWER")
print("=" * 60)
print(answer)
print("=" * 60)
