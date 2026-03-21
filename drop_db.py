import asyncio
import logging

from database import engine, Base
import models.user
import models.otp
import models.rule
import models.webhook_log

logging.basicConfig(level=logging.INFO)

async def drop_all():
    logging.info("Dropping all tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logging.info("All tables dropped.")

if __name__ == "__main__":
    asyncio.run(drop_all())
