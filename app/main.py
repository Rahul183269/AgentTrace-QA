
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.chatbot import generate_response
from app.policies import check_refund_eligibility

app = FastAPI(
    title="AgentTrace QA",
    description="AI Customer Support Chatbot",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


class RefundCheckRequest(BaseModel):
    days_since_purchase: int = Field(ge=0)


class RefundCheckResponse(BaseModel):
    eligible: bool
    message: str


@app.get("/")
def health_check():
    return {"status": "AgentTrace QA is running"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer = generate_response(request.message)
        return ChatResponse(response=answer)

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


@app.post("/refund-check", response_model=RefundCheckResponse)
def refund_check(request: RefundCheckRequest):

    eligible = check_refund_eligibility(
        request.days_since_purchase
    )

    if eligible:
        message = "Customer is eligible for a refund."
    else:
        message = "Customer is not eligible for a refund."

    return RefundCheckResponse(
        eligible=eligible,
        message=message
    )