from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class RuleCreate(BaseModel):
    name: str = Field(..., max_length=150, examples=["Forward HDFC OTPs"])
    match_sender: str | None = Field(
        None, max_length=100, examples=["HDFC"], description="Partial sender match (case-insensitive)"
    )
    match_service: str | None = Field(
        None, max_length=100, examples=["Banking"], description="Partial service match (case-insensitive)"
    )
    webhook_url: HttpUrl = Field(..., examples=["https://webhook.site/your-uuid"])
    enabled: bool = True


class RuleResponse(BaseModel):
    id: int
    name: str
    match_sender: str | None
    match_service: str | None
    webhook_url: str
    enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}
