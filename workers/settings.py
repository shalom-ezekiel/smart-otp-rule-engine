import logging

from job_queue.redis_settings import parse_redis_settings
from workers.otp_worker import process_otp

logger = logging.getLogger(__name__)


class WorkerSettings:
    functions = [process_otp]
    redis_settings = parse_redis_settings()
    queue_name = "arq:queue"
    keep_result = 3600  # keep job results for 1 hour
