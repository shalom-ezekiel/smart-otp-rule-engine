from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_otps: int
    otps_today: int
    otps_by_service: dict[str, int]
    total_rules: int
    active_rules: int
    webhooks_fired: int
    webhooks_succeeded: int
    webhooks_failed: int
