from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


AgentStatus = Literal["starting", "healthy", "busy", "offline"]


class RegisterRequest(BaseModel):
    name: str
    agent_type: str
    version: str
    framework: str
    capabilities: list[str] = Field(default_factory=list)
    hostname: str | None = None
    pid: int | None = None


class HeartbeatRequest(BaseModel):
    status: AgentStatus = "healthy"
    cpu_percent: float | None = None
    memory_percent: float | None = None
    active_tasks: int = 0


class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    agent_type: str
    version: str
    framework: str
    hostname: str
    pid: int
    capabilities: list[str]
    status: AgentStatus
    cpu_percent: float | None
    memory_percent: float | None
    active_tasks: int
    started_at: datetime
    last_heartbeat_at: datetime | None
