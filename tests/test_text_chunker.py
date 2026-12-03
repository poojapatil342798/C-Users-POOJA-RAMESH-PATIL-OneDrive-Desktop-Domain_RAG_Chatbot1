
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from document_loader import extract_text_from_pdf
from text_chunker import create_text_chunks

pdf_path = BASE_DIR / "documents" / "sample.pdf"

documents = extract_text_from_pdf(str(pdf_path))

chunks = create_text_chunks(documents)

print("\nTEXT CHUNKING SUCCESSFUL!")
print("Total PDF pages:", len(documents))
print("Total text chunks:", len(chunks))

for index, chunk in enumerate(chunks[:3], start=1):
    print(f"\nChunk {index}")
    print("Source:", chunk["source"])
    print("Page:", chunk["page"])
    print("Text:", chunk["text"])
    print("-" * 50)
