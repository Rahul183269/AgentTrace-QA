
from app.retrieval import (
    get_embedding,
    cosine_similarity,
    retrieve_relevant_chunks
)


def test_embedding_generation():
    embedding = get_embedding(
        "What is the company refund policy?"
    )

    assert isinstance(embedding, list)
    assert len(embedding) > 0
    assert all(isinstance(value, float) for value in embedding)


def test_cosine_similarity():
    vector_a = [1.0, 0.0, 0.0]
    vector_b = [1.0, 0.0, 0.0]

    score = cosine_similarity(vector_a, vector_b)

    assert score == 1.0


def test_cosine_similarity_different_vectors():
    vector_a = [1.0, 0.0]
    vector_b = [0.0, 1.0]

    score = cosine_similarity(vector_a, vector_b)

    assert score == 0.0


def test_refund_question_retrieves_refund_policy():
    results = retrieve_relevant_chunks(
        "Can I return a product and get my money back?",
        top_k=3
    )

    assert len(results) > 0
    assert "REFUND" in results[0]["text"].upper()


def test_shipping_question_retrieves_shipping_policy():
    results = retrieve_relevant_chunks(
        "How many days will delivery take?",
        top_k=3
    )

    assert len(results) > 0
    assert "SHIPPING" in results[0]["text"].upper()
