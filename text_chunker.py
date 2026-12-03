
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_text_chunks(documents):

    if not documents:
        return []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    chunks = []

    for document in documents:

        text = document["text"]

        split_texts = text_splitter.split_text(text)

        for chunk in split_texts:

            chunks.append({
                "text": chunk,
                "source": document["source"],
                "page": document["page"]
            })

    return chunks
