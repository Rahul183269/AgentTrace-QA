from pydantic import BaseModel, Field


class SupportResponse(BaseModel):
    category: str = Field(
        description="Customer support query category"
    )
    answer: str = Field(
        min_length=1,
        description="Customer support response"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0
    )
    requires_human: bool