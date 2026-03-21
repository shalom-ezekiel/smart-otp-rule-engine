import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import AsyncSessionLocal
from models.otp import OTPRecord
from models.rule import Rule
from services.webhook import trigger_webhook

logger = logging.getLogger(__name__)


async def process_otp(ctx: dict, otp_id: int) -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(OTPRecord).where(OTPRecord.id == otp_id))
        otp_record = result.scalar_one_or_none()
        if not otp_record:
            logger.warning("process_otp: OTPRecord id=%s not found", otp_id)
            return

        rules_result = await db.execute(select(Rule).where(Rule.enabled == True))  # noqa: E712
        rules = list(rules_result.scalars().all())

        for rule in rules:
            if _matches(rule, otp_record):
                logger.info("Rule '%s' matched OTP id=%s -> triggering webhook", rule.name, otp_id)
                payload = {
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "otp": otp_record.otp,
                    "sender": otp_record.sender,
                    "service": otp_record.service,
                    "message": otp_record.message,
                    "timestamp": otp_record.timestamp.isoformat() if otp_record.timestamp else None,
                }
                await trigger_webhook(
                    rule.webhook_url,
                    payload,
                    db=db,
                    rule_id=rule.id,
                    otp_id=otp_record.id,
                )


def _matches(rule: Rule, record: OTPRecord) -> bool:
    if rule.match_sender:
        if not record.sender or rule.match_sender.lower() not in record.sender.lower():
            return False
    if rule.match_service:
        if not record.service or rule.match_service.lower() not in record.service.lower():
            return False
    return True
