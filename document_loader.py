
from pypdf import PdfReader
from pathlib import Path


def extract_text_from_pdf(pdf_file):

    documents = []

    try:
        reader = PdfReader(pdf_file)

        filename = Path(
            getattr(pdf_file, "name", str(pdf_file))
        ).name

        if reader.is_encrypted:
            raise ValueError("Encrypted PDF is not supported.")

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text()

            if text and text.strip():

                documents.append({
                    "text": text.strip(),
                    "source": filename,
                    "page": page_number
                })

        return documents

    except Exception as error:
        raise RuntimeError(
            f"PDF extraction failed: {error}"
        ) from error


def extract_text_from_multiple_pdfs(pdf_files):

    all_documents = []

    for pdf_file in pdf_files:
        documents = extract_text_from_pdf(pdf_file)
        all_documents.extend(documents)

    return all_documents
