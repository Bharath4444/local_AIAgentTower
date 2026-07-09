# AI Agent Control Tower

Local MVP for monitoring real Python agent processes. Agents register with a FastAPI control tower, heartbeat every 3 seconds with live process metrics, and appear in a React dashboard that polls the API.

## Prerequisites

- Python 3.11+
- Node.js 20+
- npm

## Run In 5 Commands

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt; npm --prefix frontend install
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --app-dir backend
npm --prefix frontend run dev
.\.venv\Scripts\python.exe spawner\spawn.py --count 3
```

Run the backend, frontend, and spawner commands in separate terminals because each stays alive while the MVP is running.

Open the dashboard at `http://127.0.0.1:5173`. The API runs at `http://127.0.0.1:8000`.

## What To Expect

- `GET /health` returns the control tower liveness status.
- `GET /agents` lists only agents that registered through the SDK.
- Demo agents heartbeat every 3 seconds with status, CPU percent, memory percent, PID, and active task count.
- If an agent process is killed without graceful unregister, the backend marks it `offline` after about 15 seconds.
- If an agent exits gracefully, it calls `/unregister/{agent_id}` and is removed.

## Database

The backend uses a single SQLite database file. By default it stores the file in the OS temp directory as `agent_control_tower.db`, which avoids local workspace permission issues during hackathon runs.

To force a project-local DB file:

```powershell
$env:CONTROL_TOWER_DB_URL = "sqlite:///./backend/control_tower.db"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --app-dir backend
```

## Useful API Calls

```powershell
curl.exe http://127.0.0.1:8000/health
curl.exe http://127.0.0.1:8000/agents
```

Manual registration check:

```powershell
curl.exe -X POST http://127.0.0.1:8000/register `
  -H "Content-Type: application/json" `
  -d "{\"name\":\"manual-demo\",\"agent_type\":\"worker\",\"version\":\"0.1\",\"framework\":\"custom\",\"capabilities\":[\"demo\"]}"
```

## Scope Notes

Intentionally deferred for this MVP: WebSockets, auth, alerting, logs/history viewers, task lists, multi-tower sync, provider discovery, and automated test coverage. The frontend uses plain polling by design.
