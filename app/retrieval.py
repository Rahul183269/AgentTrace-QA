
import math
import os

from app.ingestion import load_knowledge_base
from app.reliability import post_with_retry


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434",
).rstrip("/")

OLLAMA_EMBED_URL = f"{OLLAMA_BASE_URL}/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text"


def get_embedding(text: str) -> list[float]:
    """Convert text into a numerical embedding using Ollama."""

    response = post_with_retry(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBEDDING_MODEL,
            "prompt": text
        },
        timeout=60,
        max_attempts=3,
        backoff_factor=0.5,
    )

    return response.json()["embedding"]


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
) -> float:

    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def retrieve_relevant_chunks(
    question: str,
    documents: list[dict] | None = None,
    top_k: int = 3
) -> list[dict]:
    """Retrieve the most relevant knowledge-base chunks."""

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    if documents is None:
        documents = load_knowledge_base()

    if not documents:
        return []

    question_embedding = get_embedding(question)

    results = []

    for document in documents:
        document_embedding = get_embedding(document["text"])

        score = cosine_similarity(
            question_embedding,
            document_embedding
        )

        results.append({
            **document,
            "score": score
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]
