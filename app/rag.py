
from app.retrieval import retrieve_relevant_chunks
from app.reliability import post_with_retry


OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
CHAT_MODEL = "qwen2.5:1.5b"

RAG_SYSTEM_PROMPT = """
You are a company customer support assistant.
Answer questions using the company policy context.
Never invent information.
If the context does not contain the answer, say you do not know.
"""


def generate_rag_response(question: str) -> dict:
    """Generate an answer using retrieved company policy documents."""

    retrieved_chunks = retrieve_relevant_chunks(
        question,
        top_k=1
    )

    if not retrieved_chunks:
        return {
            "answer": (
                "I don't have that information in the company "
                "policy documents. Please contact customer support."
            ),
            "sources": []
        }

    context = "\n\n".join(
        chunk["text"] for chunk in retrieved_chunks
    )

    prompt = f"""
Policy:
{context}

Customer question:
{question}

Answer the question based on the policy.
For refund questions, explain the 7-day rule accurately.
"""

    print("\n========== RETRIEVED CONTEXT ==========")
    print(context)

    print("\n========== CUSTOMER QUESTION ==========")
    print(question)

    print("\n========== FINAL PROMPT ==========")
    print(prompt)

    response = post_with_retry(
        OLLAMA_GENERATE_URL,
        json={
            "model": CHAT_MODEL,
            "system": RAG_SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=120,
        max_attempts=3,
        backoff_factor=0.5,
    )

    answer = response.json()["response"].strip()

    sources = [
        {
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "score": round(chunk["score"], 4)
        }
        for chunk in retrieved_chunks
    ]

    return {
        "answer": answer,
        "sources": sources
    }
