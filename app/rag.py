
from app.retrieval import retrieve_relevant_chunks
from app.llm_provider import LLMProvider, OllamaProvider


CHAT_MODEL = "qwen2.5:1.5b"

RAG_SYSTEM_PROMPT = """
You are a company customer support assistant.
Answer questions using the company policy context.
Never invent information.
If the context does not contain the answer, say you do not know.
"""


def generate_rag_response(question: str, provider: LLMProvider | None = None) -> dict:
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

    provider = provider or OllamaProvider()

    answer = provider.generate(
        prompt=prompt,
        system_prompt=RAG_SYSTEM_PROMPT,
        model=CHAT_MODEL,
        temperature=0,
    )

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
