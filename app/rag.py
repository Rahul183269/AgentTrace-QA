
import requests

from app.retrieval import retrieve_relevant_chunks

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

    # 1. Retrieve relevant policy chunks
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

    # 2. Prepare policy context
    context = "\n\n".join(
        chunk["text"] for chunk in retrieved_chunks
    )

    # 3. Prepare customer prompt
    prompt = f"""
Policy:
{context}

Customer question:
{question}

Answer the question based on the policy.
For refund questions, explain the 7-day rule accurately.
"""

    # 4. Debug information
    print("\n========== RETRIEVED CONTEXT ==========")
    print(context)

    print("\n========== CUSTOMER QUESTION ==========")
    print(question)

    print("\n========== FINAL PROMPT ==========")
    print(prompt)

    # 5. Generate response using Ollama
    response = requests.post(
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
        timeout=120
    )

    response.raise_for_status()

    answer = response.json()["response"].strip()

    # 6. Collect source information
    sources = [
        {
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "score": round(chunk["score"], 4)
        }
        for chunk in retrieved_chunks
    ]

    # 7. Return answer and sources
    return {
        "answer": answer,
        "sources": sources
    }
