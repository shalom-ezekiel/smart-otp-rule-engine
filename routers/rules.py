from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.rule import Rule
from schemas.rule import RuleCreate, RuleResponse

router = APIRouter(prefix="/rules", tags=["Rules"])


@router.post("", response_model=RuleResponse, status_code=status.HTTP_201_CREATED)
async def create_rule(payload: RuleCreate, db: AsyncSession = Depends(get_db)) -> Rule:
    """
    Create new matching rule.

    Rules are evaluated after every incoming OTP. When all non-null
    conditions match case insensitive substring, the configured
    webhook_url receives the POST with the OTP data.
    """
    rule = Rule(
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
async def list_rules(db: AsyncSession = Depends(get_db)) -> list[Rule]:
    """Return all rules ordered by newest first."""
    result = await db.execute(select(Rule).order_by(Rule.id.desc()))
    return list(result.scalars().all())
