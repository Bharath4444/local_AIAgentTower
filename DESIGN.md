# Design Notes

## Goal

Build the smallest useful local control tower for real agent processes:

1. A running Python process registers itself.
2. It heartbeats with live metrics.
3. The backend marks stale agents offline.
4. A dashboard polls and renders current state.

No dashboard rows are mocked.

## Runtime Flow

```mermaid
sequenceDiagram
    participant Spawner as spawner/spawn.py
    participant Agent as demo_agent.py
    participant SDK as ControlTowerAgent
    participant API as FastAPI backend
    participant DB as SQLite
    participant UI as React dashboard

    Spawner->>Agent: subprocess.Popen
    Agent->>SDK: start()
    SDK->>API: POST /register
    API->>DB: insert Agent
    loop every 3s
        SDK->>API: POST /heartbeat/{agent_id}
        API->>DB: update status and metrics
    end
    loop every 2.5s
        UI->>API: GET /agents
        API->>DB: read current agents
    end
    loop every 5s
        API->>DB: mark stale agents offline
    end
```

## Backend

- `backend/main.py` owns FastAPI app setup, CORS, startup, shutdown, and routes.
- `backend/database.py` owns SQLAlchemy engine/session setup and DB initialization.
- `backend/models.py` contains the single `Agent` table.
- `backend/schemas.py` defines request and response contracts.
- `backend/registry.py` performs registration, heartbeat, lookup, unregister, and stale-agent updates.
- `backend/offline_monitor.py` runs the single background loop that marks missed-heartbeat agents offline.

The backend deliberately avoids repository layers, event buses, provider abstractions, auth, WebSockets, and metric history.

## Agent Runtime

- `agent_sdk/agent_sdk.py` exposes one class: `ControlTowerAgent`.
- `start()` registers the process and starts a daemon heartbeat thread.
- The heartbeat payload uses `psutil.Process(os.getpid())` for live CPU and memory.
- `stop()` calls `/unregister/{agent_id}` for graceful shutdown.
- Killed processes stop heartbeating and become `offline` through the monitor.

## Frontend

- React + TypeScript + Vite.
- `frontend/src/api.ts` contains fetch wrappers.
- `frontend/src/App.tsx` polls `/agents` every 2.5 seconds.
- `SummaryCards` computes total, healthy, busy, and offline counts client-side.
- `AgentTable` renders the live process list.
- `AgentDetail` shows metadata and the latest inline metrics for the selected agent.

There is no router, charting, socket transport, or mocked fallback dataset.

## Operational Notes

Default ports:

- Backend: `127.0.0.1:8000`
- Frontend: `127.0.0.1:5173`

Runtime output should be redirected to logs when starting detached processes during automation or verification. Persistent commands such as Uvicorn, Vite, and agent spawners should not be run in the foreground by automation.
