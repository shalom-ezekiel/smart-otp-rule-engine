from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.otp import OTPRecord
from models.rule import Rule
from services.webhook import trigger_webhook

logger = logging.getLogger(__name__)


async def run_rules(otp_record: OTPRecord, db: AsyncSession) -> None:
    """
    Evaluate all enabled rules against the given OTP record.
    Fires the webhook for every matching rule.
    """
    result = await db.execute(select(Rule).where(Rule.enabled == True))  # noqa: E712
    rules: list[Rule] = list(result.scalars().all())

    for rule in rules:
        if _matches(rule, otp_record):
            logger.info(
                "Rule '%s' (id=%s) matched OTP record id=%s — triggering webhook",
                rule.name,
                rule.id,
                otp_record.id,
            )
            payload = {
                "rule_id": rule.id,
                "rule_name": rule.name,
                "otp": otp_record.otp,
                "sender": otp_record.sender,
                "service": otp_record.service,
                "message": otp_record.message,
                "timestamp": otp_record.timestamp.isoformat(),
            }
            await trigger_webhook(rule.webhook_url, payload)


def _matches(rule: Rule, record: OTPRecord) -> bool:
    """
    A rule matches if ALL non-null conditions are satisfied.
    Matching is case-insensitive substring comparison.
    """
    if rule.match_sender:
        if not record.sender or rule.match_sender.lower() not in record.sender.lower():
            return False
    if rule.match_service:
        if not record.service or rule.match_service.lower() not in record.service.lower():
            return False
    return True
