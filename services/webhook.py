import logging

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from models.webhook_log import WebhookLog

logger = logging.getLogger(__name__)


async def trigger_webhook(
    url: str,
    payload: dict,
    db: AsyncSession | None = None,
    rule_id: int | None = None,
    otp_id: int | None = None,
) -> None:
    status_code = None
    response_body = None
    success = False

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=payload)
            status_code = resp.status_code
            response_body = resp.text[:1000]
            success = resp.is_success
            logger.info("Webhook %s -> %s", url, status_code)
    except Exception as exc:
        response_body = str(exc)
        logger.warning("Webhook %s failed: %s", url, exc)

    if db is not None:
        try:
            async with db.begin_nested():
                log = WebhookLog(
                    rule_id=rule_id,
                    otp_id=otp_id,
                    webhook_url=url,
                    status_code=status_code,
                    response_body=response_body,
                    success=success,
                )
                db.add(log)
                await db.flush()
        except Exception as exc:
            logger.exception("Failed to persist webhook log for %s: %s", url, exc)
