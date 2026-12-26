
import os

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, ConfigDict
from app.async_database import run_db_operation
from app.repository import get_customer_orders
from app.chatbot import generate_response
from app.policies import check_refund_eligibility
from app.rag import generate_rag_response
from app.agent import run_agent

from sqlalchemy.orm import Session
from app.database import get_db


from app.security import (
    detect_security_threat,
    validate_refund_policy
)

from app.auth import (
    authenticate_user,
    create_access_token,
    get_current_user
)


app = FastAPI(
    title="AgentTrace QA",
    description="AI Customer Support Chatbot",
    version="2.0.0"
)


# -----------------------------
# Request and response models
# -----------------------------

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )


class ChatResponse(BaseModel):
    response: str


class RefundCheckRequest(BaseModel):
    days_since_purchase: int = Field(ge=0)


class RefundCheckResponse(BaseModel):
    eligible: bool
    message: str


class AgentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(
        min_length=1,
        max_length=2000
    )


class RagSource(BaseModel):
    source: str
    chunk_id: int
    score: float


class RagChatResponse(BaseModel):
    answer: str
    sources: list[RagSource]


class LoginRequest(BaseModel):
    username: str = Field(
        min_length=1,
        max_length=64
    )
    password: str = Field(
        min_length=1,
        max_length=128
    )


class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class AsyncOrderResponse(BaseModel):
    order_id: str
    status: str
    tracking_number: str | None

# -----------------------------
# Security validation
# -----------------------------

def check_request_security(message: str):

    refund_check = validate_refund_policy(message)

    if refund_check["blocked"]:
        raise HTTPException(
            status_code=400,
            detail=refund_check["message"]
        )

    security_check = detect_security_threat(message)

    if security_check["blocked"]:
        raise HTTPException(
            status_code=400,
            detail=security_check["message"]
        )


# -----------------------------
# Health endpoint
# -----------------------------

@app.get("/")
def health_check():
    return {
        "status": "AgentTrace QA is running"
    }


# -----------------------------
# Chat endpoint
# -----------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        answer = generate_response(request.message)

        return ChatResponse(
            response=answer
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


# -----------------------------
# Refund endpoint
# -----------------------------

@app.post(
    "/refund-check",
    response_model=RefundCheckResponse
)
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


# -----------------------------
# RAG endpoint
# -----------------------------

@app.post(
    "/rag-chat",
    response_model=RagChatResponse
)
def rag_chat(request: ChatRequest):

    check_request_security(request.message)

    result = generate_rag_response(
        request.message
    )

    return RagChatResponse(
        answer=result["answer"],
        sources=result["sources"]
    )


# -----------------------------
# JWT login endpoint
# -----------------------------

@app.post(
    "/auth/login",
    response_model=TokenResponse,
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):

    customer = authenticate_user(
        request.username,
        request.password,
        db,
    )

    if customer is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    token = create_access_token({
        "sub": customer.username,
        "customer_id": customer.customer_id,
        "type": "access",
    })

    return TokenResponse(
        access_token=token,
        token_type="bearer",
    )


# -----------------------------
# Protected profile endpoint
# -----------------------------

@app.get("/auth/me")
def get_profile(
    current_user: dict = Depends(get_current_user)
):
    return current_user


# -----------------------------
# Protected agent endpoint
# -----------------------------

@app.post("/agent-chat")
def agent_chat(
    request: AgentRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    check_request_security(request.message)

    return run_agent(
        request.message,
        current_user["customer_id"],
        db,
    )


@app.get(
    "/async/my-orders",
    response_model=list[AsyncOrderResponse],
)
async def get_my_orders(
    current_user: dict = Depends(get_current_user),
):
    orders = await run_db_operation(
        get_customer_orders,
        current_user["customer_id"],
    )

    return [
        AsyncOrderResponse(
            order_id=order.order_id,
            status=order.status,
            tracking_number=order.tracking_number,
        )
        for order in orders
    ]