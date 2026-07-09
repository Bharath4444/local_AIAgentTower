import asyncio
import os

from database import SessionLocal
from registry import mark_stale_agents_offline


HEARTBEAT_TIMEOUT_SECONDS = int(os.getenv("HEARTBEAT_TIMEOUT_SECONDS", "15"))
OFFLINE_MONITOR_INTERVAL_SECONDS = 5


async def offline_monitor_loop() -> None:
    while True:
        await asyncio.sleep(OFFLINE_MONITOR_INTERVAL_SECONDS)
        db = SessionLocal()
        try:
            mark_stale_agents_offline(db, HEARTBEAT_TIMEOUT_SECONDS)
        finally:
            db.close()
