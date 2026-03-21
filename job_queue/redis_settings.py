import logging
from urllib.parse import parse_qs, urlparse

from arq.connections import RedisSettings

from config import settings

logger = logging.getLogger(__name__)


def _redacted_redis_url() -> str:
    parsed = urlparse(settings.redis_url)
    if not parsed.hostname:
        return "<invalid redis url>"
    auth = ""
    if parsed.username:
        auth = parsed.username
        if parsed.password:
            auth += ":***"
        auth += "@"
    elif parsed.password:
        auth = ":***@"
    port = f":{parsed.port}" if parsed.port else ""
    path = parsed.path or ""
    return f"{parsed.scheme}://{auth}{parsed.hostname}{port}{path}"


def _parse_int_query_value(query: dict[str, list[str]], key: str, default: int) -> int:
    raw_value = query.get(key, [str(default)])[0]
    try:
        return int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"REDIS_URL query parameter '{key}' must be an integer") from exc


def parse_redis_settings() -> RedisSettings:
    parsed = urlparse(settings.redis_url)
    if parsed.scheme not in {"redis", "rediss"}:
        raise ValueError("REDIS_URL must start with redis:// or rediss://")
    if not parsed.hostname:
        raise ValueError("REDIS_URL must include a hostname")

    ssl_enabled = parsed.scheme == "rediss"
    try:
        port = parsed.port or 6379
    except ValueError as exc:
        logger.error("Invalid Redis port in REDIS_URL: %s", _redacted_redis_url())
        raise ValueError("REDIS_URL contains an invalid port") from exc

    path = (parsed.path or "").lstrip("/")
    database = 0
    if path:
        try:
            database = int(path)
        except ValueError as exc:
            logger.error("Invalid Redis database in REDIS_URL: %s", _redacted_redis_url())
            raise ValueError("REDIS_URL path must be a numeric database index") from exc

    query = parse_qs(parsed.query)
    return RedisSettings(
        host=parsed.hostname,
        port=port,
        username=parsed.username,
        password=parsed.password,
        database=database,
        ssl=ssl_enabled,
        conn_timeout=_parse_int_query_value(query, "conn_timeout", 1),
        conn_retries=_parse_int_query_value(query, "conn_retries", 5),
        conn_retry_delay=_parse_int_query_value(query, "conn_retry_delay", 1),
    )
