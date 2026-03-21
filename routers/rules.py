from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.rule import Rule
from models.user import User
from schemas.rule import RuleCreate, RuleResponse
from services.auth import get_current_user

router = APIRouter(prefix="/rules", tags=["Rules"])


@router.post("", response_model=RuleResponse, status_code=status.HTTP_201_CREATED)
async def create_rule(
    payload: RuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Rule:
    """
    Create new matching rule.

    Rules are evaluated after every incoming OTP. When all non-null
    conditions match case insensitive substring, the configured
    webhook_url receives the POST with the OTP data.
    """
    rule = Rule(
        user_id=current_user.id,
        name=payload.name,
        match_sender=payload.match_sender,
        match_service=payload.match_service,
        webhook_url=str(payload.webhook_url),
        enabled=payload.enabled,
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.get("", response_model=list[RuleResponse])
async def list_rules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Rule]:
    """Return all rules ordered by newest first."""
    result = await db.execute(
        select(Rule).where(Rule.user_id == current_user.id).order_by(Rule.id.desc())
    )
    return list(result.scalars().all())
