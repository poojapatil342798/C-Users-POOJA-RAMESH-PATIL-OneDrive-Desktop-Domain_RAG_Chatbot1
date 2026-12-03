
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from document_loader import extract_text_from_pdf
from text_chunker import create_text_chunks
from vector_store import create_vector_store, search_documents


pdf_path = BASE_DIR / "documents" / "sample.pdf"

print("Reading PDF...")

documents = extract_text_from_pdf(str(pdf_path))

print("Creating text chunks...")

chunks = create_text_chunks(documents)

print("Total chunks:", len(chunks))

index, model = create_vector_store(chunks)

print("\nTesting similarity search...")

question = "What are the primary goals of a literature review?"

results = search_documents(
    question,
    index,
    chunks,
    model,
    top_k=3
)

print("\nVECTOR SEARCH SUCCESSFUL!")

for number, result in enumerate(results, start=1):

    print(f"\nResult {number}")
    print("Page:", result["page"])
    print("Similarity:", round(result["similarity_score"], 3))
    print("Text:", result["text"][:300])
    print("-" * 50)
