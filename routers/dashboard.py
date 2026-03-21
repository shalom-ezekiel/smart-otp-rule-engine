from __future__ import annotations

from typing import Any
from datetime import datetime, date

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.otp import OTPRecord
from models.rule import Rule
from models.webhook_log import WebhookLog
from models.user import User
from services.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict[str, Any]:
    # 1. Total OTPs
    total_otps = await db.scalar(select(func.count()).select_from(OTPRecord).where(OTPRecord.user_id == current_user.id))
    
    # 2. OTPs today
    today = date.today()
    otps_today = await db.scalar(
        select(func.count())
        .select_from(OTPRecord)
        .where(OTPRecord.user_id == current_user.id)
        .where(func.date(OTPRecord.timestamp) == today)
    )

    # 3. OTPs by service
    service_counts = await db.execute(
        select(OTPRecord.service, func.count(OTPRecord.id))
        .where(OTPRecord.user_id == current_user.id)
        .group_by(OTPRecord.service)
    )
    otps_by_service = {row[0]: row[1] for row in service_counts}

    # 4. Rules stats
    total_rules = await db.scalar(select(func.count()).select_from(Rule).where(Rule.user_id == current_user.id))
    active_rules = await db.scalar(
        select(func.count()).select_from(Rule).where(Rule.user_id == current_user.id).where(Rule.enabled == True)
    )

    # 5. Webhook stats
    webhooks_fired = await db.scalar(
        select(func.count())
        .select_from(WebhookLog)
        .join(Rule, Rule.id == WebhookLog.rule_id)
        .where(Rule.user_id == current_user.id)
    )
    webhooks_succeeded = await db.scalar(
        select(func.count())
        .select_from(WebhookLog)
        .join(Rule, Rule.id == WebhookLog.rule_id)
        .where(Rule.user_id == current_user.id)
        .where(WebhookLog.status_code >= 200)
        .where(WebhookLog.status_code < 300)
    )
    webhooks_failed = await db.scalar(
        select(func.count())
        .select_from(WebhookLog)
        .join(Rule, Rule.id == WebhookLog.rule_id)
        .where(Rule.user_id == current_user.id)
        .where((WebhookLog.status_code < 200) | (WebhookLog.status_code >= 300))
    )

    return {
        "total_otps": total_otps or 0,
        "otps_today": otps_today or 0,
        "otps_by_service": otps_by_service,
        "total_rules": total_rules or 0,
        "active_rules": active_rules or 0,
        "webhooks_fired": webhooks_fired or 0,
        "webhooks_succeeded": webhooks_succeeded or 0,
        "webhooks_failed": webhooks_failed or 0,
    }
