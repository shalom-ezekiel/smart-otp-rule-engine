from pydantic import BaseModel


class AIRuleSuggestion(BaseModel):
    suggested_sender: str | None = None
    suggested_service: str | None = None
    confidence: str  # "low" | "medium" | "high"
    reasoning: str
