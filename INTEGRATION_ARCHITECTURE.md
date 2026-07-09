# Integration Layers Overview

## Architecture: How Third-Party Agents Connect

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER'S AGENT CODE                           │
│  (LangGraph, CrewAI, PydanticAI, Custom, Node.js, Go, Rust)    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                    ┌────┴───────────────────────────────┐
                    │                                    │
         ┌──────────▼──────────┐            ┌──────────▼──────────┐
         │ Option 1: Use SDK   │            │ Option 2: HTTP API  │
         │ (Python Only)       │            │ (Any Language)      │
         │                     │            │                     │
         │ from agent_sdk      │            │ curl POST /register │
         │ import              │            │ curl POST /heartbeat│
         │ ControlTowerAgent   │            │ curl POST           │
         │                     │            │   /unregister       │
         └──────────┬──────────┘            └──────────┬──────────┘
                    │                                  │
                    └──────────────────┬───────────────┘
                                       │
                    ┌──────────────────▼────────────┐
                    │   CONTROL TOWER API           │
                    │  (Backend: FastAPI)           │
                    │                               │
                    │  POST /register               │
                    │  POST /heartbeat/{id}         │
                    │  POST /unregister/{id}        │
                    │  GET /agents                  │
                    └──────────────────┬────────────┘
                                       │
                    ┌──────────────────┴──────────────┐
                    │                                 │
         ┌──────────▼──────────┐        ┌────────────▼─────────┐
         │  SQLite Database    │        │  Frontend Dashboard  │
         │                     │        │  (React/TypeScript)  │
         │  - agents table     │        │                      │
         │  - metrics history  │        │  Real-time updates   │
         │  - status tracking  │        │  Agent monitoring    │
         └─────────────────────┘        └──────────────────────┘
```

---

## Integration Decision Tree

```
START: You want to monitor your agent
  │
  └─ Is your agent written in Python?
      │
      ├─ YES
      │  │
      │  └─ Do you want minimal code changes?
      │     │
      │     ├─ YES (Recommended)
      │     │  └─ USE OPTION 1: Python SDK
      │     │     (3-5 lines of code)
      │     │
      │     └─ NO (Want full control)
      │        └─ USE OPTION 2A: Direct HTTP (Python requests)
      │           (15-20 lines of code)
      │
      └─ NO (Other language: Node.js, Go, Rust, etc.)
         │
         └─ USE OPTION 2B: HTTP API
            (Language-specific HTTP library)
            (Similar complexity to Python HTTP version)
```

---

## Implementation Complexity Comparison

```
                    Lines of Code    Setup Time    Learning Curve
                    ──────────────   ──────────    ──────────────
Option 1: SDK            3-10         < 1 min        Very Low
Option 2A: HTTP (Py)    15-30         2-5 min        Low
Option 2B: HTTP (Other) 20-50         5-10 min       Low
```

---

## Minimal Integration Examples

### Option 1: Python SDK (RECOMMENDED for Python)
```python
from agent_sdk import ControlTowerAgent

tower = ControlTowerAgent(name="my-agent", framework="langraph", ...)
tower.start()
# ... your code ...
tower.stop()
```
✅ Automatic heartbeat
✅ Auto CPU/memory collection
✅ Minimal code
✅ Thread-safe

---

### Option 2A: Python Direct HTTP
```python
import requests, threading, os, psutil, time

class Monitor:
    def __init__(self):
        # Register
        r = requests.post('http://localhost:8000/register', 
                         json={'name':'agent',...})
        self.id = r.json()['id']
        # Heartbeat thread
        threading.Thread(target=self._heartbeat, daemon=True).start()
    
    def _heartbeat(self):
        while True:
            requests.post(f'http://localhost:8000/heartbeat/{self.id}',
                         json={'active_tasks': 0,...})
            time.sleep(3)
    
    def stop(self):
        requests.post(f'http://localhost:8000/unregister/{self.id}')
```
✅ Full control
✅ No dependencies (just requests)
✅ More code

---

### Option 2B: Non-Python (Node.js Example)
```javascript
const fetch = require('node-fetch');

// Register
const registerRes = await fetch('http://localhost:8000/register', {
  method: 'POST',
  body: JSON.stringify({name: 'my-agent', framework: 'nodejs', ...})
});
const {id} = await registerRes.json();

// Heartbeat loop
setInterval(async () => {
  await fetch(`http://localhost:8000/heartbeat/${id}`, {
    method: 'POST',
    body: JSON.stringify({
      status: 'busy',
      active_tasks: taskQueue.length
    })
  });
}, 3000);

// Unregister on exit
process.on('exit', () => {
  fetch(`http://localhost:8000/unregister/${id}`, {method: 'POST'});
});
```
✅ Language-agnostic
✅ Works with any framework
✅ More code

---

## What Gets Registered?

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "langraph-research-agent",
  "agent_type": "worker",
  "version": "1.0.0",
  "framework": "langraph",
  "hostname": "my-laptop",
  "pid": 12345,
  "capabilities": ["research", "analysis"],
  "status": "healthy",
  "cpu_percent": 25.5,
  "memory_percent": 45.2,
  "active_tasks": 3,
  "started_at": "2024-01-15T10:30:00Z",
  "last_heartbeat_at": "2024-01-15T10:30:15Z"
}
```

---

## Heartbeat Payload

Sent every 3 seconds to keep agent marked "online":

```json
{
  "status": "busy",
  "cpu_percent": 25.5,
  "memory_percent": 45.2,
  "active_tasks": 3
}
```

**Status values:**
- `starting` - Agent initializing
- `healthy` - Running, no active tasks
- `busy` - Running with active tasks
- `offline` - Not sending heartbeats

---

## Framework Integration Checklist

### LangGraph ✅
- [x] Use SDK wrapper (easiest)
- [x] Works out of box
- [x] Example in FRAMEWORK_EXAMPLES.py

### CrewAI ✅
- [x] Use CrewAIMonitor class (in examples)
- [x] Wrap Crew object
- [x] Track task count

### PydanticAI ✅
- [x] Use context manager wrapper
- [x] Track async runs
- [x] Example in FRAMEWORK_EXAMPLES.py

### AutoGen ✅
- [x] Use AutoGenMonitor class
- [x] Wrap multi-agent system
- [x] Example in FRAMEWORK_EXAMPLES.py

### Custom Python ✅
- [x] Use SDK wrapper
- [x] Set agent_type and framework
- [x] Track active tasks

### Node.js ✅
- [x] Use HTTP API directly
- [x] Use fetch or axios
- [x] No SDK needed

### Go ✅
- [x] Use HTTP API with net/http
- [x] Make POST requests
- [x] No SDK needed

### Rust ✅
- [x] Use reqwest library
- [x] Make HTTP requests
- [x] No SDK needed

---

## Common Task Assignments

| Task | Who Handles | How |
|------|-------------|-----|
| Registration | SDK or User | POST /register once at startup |
| Heartbeat sending | SDK or User (thread) | POST /heartbeat every 3 seconds |
| CPU collection | SDK auto | Uses psutil.Process |
| Memory collection | SDK auto | Uses psutil.Process |
| Task tracking | User | Set tower.active_tasks |
| Unregistration | SDK or User | POST /unregister on exit |

---

## Recommended Approach by Framework

| Framework | Recommended | Code Example |
|-----------|-------------|--------------|
| LangGraph | SDK wrapper | 3 lines |
| CrewAI | Monitor class | 15 lines |
| PydanticAI | SDK wrapper | 5 lines |
| AutoGen | Monitor class | 20 lines |
| Langchain | SDK wrapper | 3 lines |
| Custom Python | SDK wrapper | 5 lines |
| Node.js | HTTP API | 30 lines |
| Go | HTTP API | 40 lines |
| Rust | HTTP API | 40 lines |

---

## Failure Modes & Handling

```
Scenario 1: Agent startup, registration fails
  Result: Agent runs without monitoring (acceptable)
  Action: Log warning, continue

Scenario 2: Agent running, heartbeat fails
  Result: Control tower marks agent offline after 15 seconds
  Action: No impact to agent, keep running

Scenario 3: Agent crashes, PID reused by OS
  Result: New agent gets same PID, old agent still registered
  Action: Use unique names, implement deduplication

Scenario 4: Multiple agents with same name
  Result: Each gets unique UUID (OK), but confusing in UI
  Action: Use unique, descriptive names per setup
```

---

## Environment Variables

```bash
# Optional env var for control tower URL
export CONTROL_TOWER_URL=http://production-tower:8000

# In your code:
import os
tower = ControlTowerAgent(
    name="agent",
    control_tower_url=os.getenv("CONTROL_TOWER_URL", "http://localhost:8000")
)
```

---

## Performance Impact

```
Sending registration:     ~10-50ms (one time)
Sending heartbeat:        ~10-50ms (every 3 seconds)
Memory overhead:          ~2-5MB (SDK thread)
CPU overhead:             <1% (heartbeat thread)
Network bandwidth:        ~1KB per heartbeat = ~280B/second
```

✅ **Negligible impact on agent performance**

---

## Security Considerations

⚠️ **Current implementation:**
- No authentication on /register, /heartbeat, /unregister endpoints
- Anyone with access to control tower URL can register fake agents
- Suitable for local/trusted networks (localhost)

🔒 **For production, consider:**
- Add API key authentication
- Restrict agent registration to known hosts
- Use HTTPS
- Implement rate limiting
- Add agent verification

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **Minimum code** | 3 lines (SDK wrapper) |
| **Max code** | 50 lines (HTTP from scratch) |
| **Languages supported** | Python, Node.js, Go, Rust, Java, C#, etc. |
| **Registration cost** | 1 HTTP call at startup |
| **Heartbeat frequency** | Every 3 seconds |
| **Heartbeat size** | ~200 bytes |
| **UUID generation** | Server-side (guaranteed unique) |
| **Duplicate handling** | Not automatic (use unique names) |
| **Offline detection** | 15 seconds after last heartbeat |
| **Re-registration** | Supported (new UUID) |

---

## Quick Decision

**Just want to monitor your agent quickly?**
→ Use Option 1: SDK Wrapper (3 lines)

**Want framework-agnostic integration?**
→ Use Option 2: HTTP API (20-50 lines)

**Using non-Python language?**
→ Use Option 2B: HTTP API (language-specific)

**Want full observability + logging + retry logic?**
→ Build on Option 2 with error handling

See `QUICK_START.md` and `INTEGRATION_GUIDE.md` for detailed examples!
