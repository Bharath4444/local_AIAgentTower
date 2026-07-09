from datetime import datetime, timezone
import os
import socket
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import Agent
from schemas import HeartbeatRequest, RegisterRequest


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def register_agent(db: Session, payload: RegisterRequest) -> Agent:
    agent = Agent(
        id=str(uuid4()),
        name=payload.name,
        agent_type=payload.agent_type,
        version=payload.version,
        framework=payload.framework,
        hostname=payload.hostname or socket.gethostname(),
        pid=payload.pid or os.getpid(),
        capabilities=payload.capabilities,
        status="starting",
        started_at=datetime.now(timezone.utc),
        last_heartbeat_at=datetime.now(timezone.utc),
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def update_heartbeat(db: Session, agent_id: str, payload: HeartbeatRequest) -> Agent:
    agent = get_agent(db, agent_id)
    agent.status = payload.status
    agent.cpu_percent = payload.cpu_percent
    agent.memory_percent = payload.memory_percent
    agent.active_tasks = payload.active_tasks
    agent.last_heartbeat_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(agent)
    return agent


def unregister_agent(db: Session, agent_id: str) -> None:
    agent = get_agent(db, agent_id)
    db.delete(agent)
    db.commit()


def list_agents(db: Session) -> list[Agent]:
    return db.query(Agent).order_by(Agent.started_at.desc()).all()


def get_agent(db: Session, agent_id: str) -> Agent:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


def mark_stale_agents_offline(db: Session, timeout_seconds: int) -> int:
    now = datetime.now(timezone.utc)
    updated = 0
    agents = db.query(Agent).filter(Agent.status != "offline").all()
    for agent in agents:
        last_heartbeat = _as_utc(agent.last_heartbeat_at)
        if last_heartbeat is None:
            continue
        age_seconds = (now - last_heartbeat).total_seconds()
        if age_seconds > timeout_seconds:
            agent.status = "offline"
            updated += 1
    if updated:
        db.commit()
    return updated
