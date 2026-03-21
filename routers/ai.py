from fastapi import APIRouter, Depends
from pydantic import BaseModel

from models.user import User
from schemas.ai import AIRuleSuggestion
from services.ai_rule_detector import suggest_rule
from services.auth import get_current_user

router = APIRouter(prefix="/ai", tags=["AI"])


class SuggestRuleRequest(BaseModel):
    sender: str
    message: str


@router.post("/suggest-rule", response_model=AIRuleSuggestion)
async def ai_suggest_rule(
    body: SuggestRuleRequest,
    current_user: User = Depends(get_current_user),
):
    result = await suggest_rule(body.sender, body.message)
    return AIRuleSuggestion(**result)
