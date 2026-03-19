from __future__ import annotations

import logging

import httpx

logger = logging.getLogger(__name__)


async def trigger_webhook(url: str, payload: dict) -> None:
    """
    Fire-and-forget async POST to the given webhook URL.
    Never raises — errors are logged only.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            logger.info("Webhook delivered to %s — status %s", url, response.status_code)
    except httpx.HTTPStatusError as exc:
        logger.error(
            "Webhook %s returned error %s: %s", url, exc.response.status_code, exc.response.text
        )
    except httpx.RequestError as exc:
        logger.error("Webhook request to %s failed: %s", url, exc)
