
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# Embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def create_vector_store(chunks):
    """
    Create a FAISS vector database from PDF text chunks.
    """

    if not chunks:
        raise ValueError("No text chunks provided.")

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    # Extract text from chunks
    texts = [
        str(chunk.get("text", ""))
        for chunk in chunks
    ]

    if not any(texts):
        raise ValueError("No valid text found in chunks.")

    print("Creating embeddings...")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    dimension = embeddings.shape[1]

    # Create FAISS index
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    print("FAISS vector database created successfully!")

    return index, model


def search_documents(
    query,
    index,
    chunks,
    model,
    top_k=3
):
    """
    Search relevant PDF chunks and return source information.
    """

    if index is None or index.ntotal == 0:
        return []

    if not chunks:
        return []

    if not query.strip():
        return []

    # Convert question into embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype=np.float32
    )

    # Search FAISS database
    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx < 0 or idx >= len(chunks):
            continue

        chunk = chunks[int(idx)]

        # Extract source information
        source_name = chunk.get(
            "source",
            chunk.get("filename", "Unknown file")
        )

        page_number = chunk.get(
            "page",
            "Unknown page"
        )

        text = chunk.get(
            "text",
            ""
        )

        # Create clean source dictionary
        result = {
            "source": source_name,
            "page": page_number,
            "text": text,
            "similarity_score": float(score)
        }

        results.append(result)

    print("\nRetrieved Sources:")

    for number, result in enumerate(results, start=1):
        print(f"\nSource {number}")
        print("File:", result["source"])
        print("Page:", result["page"])
        print(
            "Similarity Score:",
            round(result["similarity_score"], 3)
        )

    return results
