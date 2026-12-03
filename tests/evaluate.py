
import csv
from pathlib import Path

from pypdf import PdfReader

from text_chunker import create_text_chunks
from vector_store import create_vector_store, search_documents


BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = BASE_DIR / "documents"
QUESTIONS_FILE = BASE_DIR / "tests" / "test_questions.csv"
REPORT_FILE = BASE_DIR / "tests" / "evaluation_report.csv"


def load_documents():
    documents = []

    for pdf_path in DOCUMENTS_DIR.glob("*.pdf"):
        reader = PdfReader(str(pdf_path))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                documents.append({
                    "text": text,
                    "source": pdf_path.name,
                    "page": page_number
                })

    return documents


def evaluate_retrieval():
    documents = load_documents()

    if not documents:
        print("No PDF documents found.")
        return

    if not QUESTIONS_FILE.exists():
        print("Evaluation questions CSV not found.")
        return

    chunks = create_text_chunks(documents)
    index, model = create_vector_store(chunks)

    total_questions = 0
    successful_retrievals = 0
    report_rows = []

    with open(QUESTIONS_FILE, "r", encoding="utf-8-sig") as file:
        questions = csv.DictReader(file)

        for item in questions:
            question = item["question"].strip()
            expected_keyword = item["expected_keyword"].strip()

            results = search_documents(
                question,
                index,
                chunks,
                model,
                top_k=3
            )

            retrieved_text = " ".join(
                result.get("text", "")
                for result in results
            ).lower()

            passed = expected_keyword.lower() in retrieved_text

            total_questions += 1

            if passed:
                successful_retrievals += 1
                status = "PASS"
            else:
                status = "FAIL"

            source_names = ", ".join(
                dict.fromkeys(
                    result.get("source", result.get("filename", "Unknown"))
                    for result in results
                )
            )

            report_rows.append({
                "question": question,
                "expected_keyword": expected_keyword,
                "status": status,
                "retrieved_sources": source_names
            })

            print(f"{status}: {question}")

    accuracy = (
        successful_retrievals / total_questions * 100
        if total_questions else 0
    )

    with open(REPORT_FILE, "w", newline="", encoding="utf-8-sig") as file:
        fieldnames = [
            "question",
            "expected_keyword",
            "status",
            "retrieved_sources"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report_rows)

    print("\n--- RAG Evaluation Results ---")
    print(f"Total Questions: {total_questions}")
    print(f"Successful Retrievals: {successful_retrievals}")
    print(f"Failed Retrievals: {total_questions - successful_retrievals}")
    print(f"Retrieval Success Rate: {accuracy:.2f}%")
    print(f"Evaluation Report Saved: {REPORT_FILE}")


if __name__ == "__main__":
    evaluate_retrieval()

