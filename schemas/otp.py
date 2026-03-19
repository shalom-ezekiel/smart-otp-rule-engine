from datetime import datetime

from pydantic import BaseModel, Field


class OTPCreate(BaseModel):
    sender: str = Field(..., max_length=100, examples=["HDFC-Bank"])
    message: str = Field(..., min_length=1, examples=["Your OTP is 482910. Valid for 5 minutes."])


class OTPResponse(BaseModel):
    id: int
    sender: str
    message: str
    otp: str | None
    service: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}
