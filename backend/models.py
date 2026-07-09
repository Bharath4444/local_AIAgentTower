from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, JSON, String

from database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    agent_type = Column(String, nullable=False)
    version = Column(String, nullable=False)
    framework = Column(String, nullable=False)
    hostname = Column(String, nullable=False)
    pid = Column(Integer, nullable=False)
    capabilities = Column(JSON, nullable=False, default=list)
    status = Column(String, nullable=False, default="starting")
    cpu_percent = Column(Float, nullable=True)
    memory_percent = Column(Float, nullable=True)
    active_tasks = Column(Integer, nullable=False, default=0)
    started_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    last_heartbeat_at = Column(DateTime(timezone=True), nullable=True)
