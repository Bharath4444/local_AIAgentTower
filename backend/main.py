import asyncio

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import get_db, init_db
from offline_monitor import offline_monitor_loop
from registry import (
    get_agent,
    list_agents,
    register_agent,
    unregister_agent,
    update_heartbeat,
)
from schemas import AgentResponse, HeartbeatRequest, RegisterRequest


app = FastAPI(title="AI Agent Control Tower")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

monitor_task: asyncio.Task | None = None


@app.on_event("startup")
async def startup() -> None:
    global monitor_task
    init_db()
    monitor_task = asyncio.create_task(offline_monitor_loop())


@app.on_event("shutdown")
async def shutdown() -> None:
    if monitor_task:
        monitor_task.cancel()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/register", response_model=AgentResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    return register_agent(db, payload)


@app.post("/heartbeat/{agent_id}", response_model=AgentResponse)
def heartbeat(agent_id: str, payload: HeartbeatRequest, db: Session = Depends(get_db)):
    return update_heartbeat(db, agent_id, payload)


@app.post("/unregister/{agent_id}")
def unregister(agent_id: str, db: Session = Depends(get_db)) -> dict[str, str]:
    unregister_agent(db, agent_id)
    return {"status": "unregistered"}


@app.get("/agents", response_model=list[AgentResponse])
def agents(db: Session = Depends(get_db)):
    return list_agents(db)


@app.get("/agents/{agent_id}", response_model=AgentResponse)
def agent_detail(agent_id: str, db: Session = Depends(get_db)):
    return get_agent(db, agent_id)
