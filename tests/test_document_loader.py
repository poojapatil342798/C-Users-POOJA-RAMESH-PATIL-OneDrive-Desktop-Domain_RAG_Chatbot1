import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from document_loader import extract_text_from_pdf

pdf_path = BASE_DIR / "documents" / "sample.pdf"

if not pdf_path.exists():
    print("ERROR: sample.pdf not found in documents folder.")
else:
    documents = extract_text_from_pdf(str(pdf_path))

    print("\nPDF EXTRACTION SUCCESSFUL!")
    print("Total pages extracted:", len(documents))

    for document in documents[:3]:
        print("\nSource:", document["source"])
        print("Page:", document["page"])
        print("Text:", document["text"][:300])
        print("-" * 50)