from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.otp import OTPRecord
from models.user import User
from schemas.otp import OTPCreate, OTPResponse
from services.auth import get_current_user
from services.otp_parser import extract_otp, extract_service
from job_queue.producer import enqueue_otp_job

router = APIRouter(prefix="/otp", tags=["OTP"])


@router.post("", response_model=OTPResponse, status_code=status.HTTP_201_CREATED)
async def receive_otp(
    payload: OTPCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OTPRecord:
    """
    Receive  incoming OTP message.

    - Extracts the OTP code and service name automatically.
    - Persists the record to the database.
    - Evaluates all enabled rules in the background and fires webhooks on matches.
    """
    otp_code = extract_otp(payload.message)
    service = extract_service(payload.message, payload.sender)

    record = OTPRecord(
        user_id=current_user.id,
        sender=payload.sender,
        message=payload.message,
        otp=otp_code,
        service=service,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    # enqueue job to Redis
    await enqueue_otp_job(record.id)

    return record


@router.get("/latest", response_model=OTPResponse)
async def get_latest_otp(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OTPRecord:
    """Return the most recently received OTP record."""
    result = await db.execute(
        select(OTPRecord)
        .where(OTPRecord.user_id == current_user.id)
        .order_by(OTPRecord.id.desc())
        .limit(1)
    )
    record = result.scalars().first()
    if not record:
        raise HTTPException(status_code=404, detail="No OTP records found.")
    return record


@router.get("/all", response_model=list[OTPResponse])
async def get_all_otps(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[OTPRecord]:
    """Return all OTP records, newest first. Supports pagination via skip/limit."""
    result = await db.execute(
        select(OTPRecord)
        .where(OTPRecord.user_id == current_user.id)
        .order_by(OTPRecord.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())
