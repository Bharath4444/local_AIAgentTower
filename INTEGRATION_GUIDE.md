# Integration Guide: Registering Third-Party Agents

Users can integrate agents built with any framework (LangGraph, CrewAI, PydanticAI, custom, etc.) with the Control Tower. This guide explains the **minimal requirements** and **best practices**.

---

## Quick Start: What Users Need to Do

### **Minimum Requirements**

1. **Make 2 HTTP calls to the Control Tower:**
   - **POST** `/register` on startup
   - **POST** `/heartbeat/{agent_id}` every 3 seconds (or periodically)

2. **That's it!** The Control Tower then:
   - Displays the agent on the dashboard
   - Tracks status, CPU, memory, active tasks
   - Marks agent offline if heartbeats stop

---

## Detailed Integration Paths

### **Path 1: Using the Provided SDK (Easiest)**

For Python-based agents, use the included `ControlTowerAgent` wrapper:

```python
# Install the SDK
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "agent_sdk"))
from agent_sdk import ControlTowerAgent

# Wrap your agent
tower_agent = ControlTowerAgent(
    name="my-langraph-agent",
    agent_type="langraph",
    version="1.0.0",
    framework="langraph",
    capabilities=["research", "analysis"],
    control_tower_url="http://localhost:8000"
)

# Start monitoring (registers + begins heartbeat)
tower_agent.start()

# Update active task count when working
tower_agent.active_tasks = 5  # Working on 5 tasks
# ... do work ...
tower_agent.active_tasks = 0  # Done

# Stop monitoring (graceful cleanup)
tower_agent.stop()
```

**Advantages:**
- ✅ Automatic heartbeat thread
- ✅ Automatic CPU/memory collection
- ✅ Graceful cleanup on exit
- ✅ 3 lines of code to integrate

**Example: LangGraph Integration**
```python
from langgraph.graph import StateGraph
from agent_sdk import ControlTowerAgent

# Create your LangGraph agent
workflow = StateGraph(AgentState)
# ... build your graph ...
app = workflow.compile()

# Wrap for monitoring
tower = ControlTowerAgent(
    name="research-agent",
    agent_type="langraph",
    version="1.0",
    framework="langraph",
    capabilities=["web_search", "summarization"],
)
tower.start()

# Use your agent normally
result = app.invoke({"query": "What is RAG?"})
tower.active_tasks = 0  # Done

tower.stop()
```

---

### **Path 2: Manual HTTP Registration (Framework-Agnostic)**

For non-Python frameworks or custom integrations, make HTTP calls directly:

#### **Step 1: Register on Startup**

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-agent",
    "agent_type": "crewai",
    "version": "1.0.0",
    "framework": "crewai",
    "capabilities": ["task_execution", "coordination"],
    "hostname": "my-machine",
    "pid": 12345
  }'
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "my-agent",
  "agent_type": "crewai",
  "status": "starting",
  ...
}
```

**Save the `id` - you'll need it for heartbeat!**

#### **Step 2: Send Heartbeat Every 3 Seconds**

```bash
curl -X POST http://localhost:8000/heartbeat/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "busy",
    "cpu_percent": 25.5,
    "memory_percent": 45.2,
    "active_tasks": 3
  }'
```

**In your code (Python example):**
```python
import requests
import threading
import os
import psutil

class CrewAIMonitor:
    def __init__(self, control_tower_url="http://localhost:8000"):
        self.control_tower_url = control_tower_url
        self.agent_id = None
        self.active_tasks = 0
        self.running = False
        
    def register(self, name, agent_type, version, framework, capabilities):
        """Register this agent with the control tower"""
        payload = {
            "name": name,
            "agent_type": agent_type,
            "version": version,
            "framework": framework,
            "capabilities": capabilities,
            "pid": os.getpid(),
        }
        response = requests.post(
            f"{self.control_tower_url}/register",
            json=payload,
            timeout=5
        )
        response.raise_for_status()
        self.agent_id = response.json()["id"]
        self.running = True
        self._start_heartbeat_thread()
        return self.agent_id
    
    def _start_heartbeat_thread(self):
        """Background thread for heartbeat"""
        def heartbeat_loop():
            process = psutil.Process(os.getpid())
            while self.running:
                try:
                    payload = {
                        "status": "busy" if self.active_tasks > 0 else "healthy",
                        "cpu_percent": process.cpu_percent(interval=None),
                        "memory_percent": process.memory_percent(),
                        "active_tasks": self.active_tasks,
                    }
                    requests.post(
                        f"{self.control_tower_url}/heartbeat/{self.agent_id}",
                        json=payload,
                        timeout=5
                    )
                except Exception as e:
                    print(f"Heartbeat failed: {e}")
                time.sleep(3)
        
        thread = threading.Thread(target=heartbeat_loop, daemon=True)
        thread.start()
    
    def stop(self):
        """Unregister agent"""
        self.running = False
        if self.agent_id:
            try:
                requests.post(
                    f"{self.control_tower_url}/unregister/{self.agent_id}",
                    timeout=5
                )
            except Exception:
                pass
```

**Usage:**
```python
from crewai import Agent, Task, Crew

monitor = CrewAIMonitor()
agent_id = monitor.register(
    name="crewai-researcher",
    agent_type="crewai",
    version="1.0",
    framework="crewai",
    capabilities=["research", "analysis"]
)

# Create your crew
researcher = Agent(
    role="Research Analyst",
    goal="Find relevant information",
    ...
)

task = Task(description="Research X", agent=researcher)
crew = Crew(agents=[researcher], tasks=[task])

# Track work
monitor.active_tasks = len(crew.tasks)
result = crew.kickoff()
monitor.active_tasks = 0

monitor.stop()
```

---

### **Path 3: Framework Wrapper Pattern**

For frameworks like CrewAI, PydanticAI, etc., create a lightweight wrapper:

```python
# pydantic_ai_monitor.py
from pydantic_ai import Agent as PydanticAgent
from agent_sdk import ControlTowerAgent
from typing import Any

class MonitoredPydanticAgent:
    """Wraps PydanticAI agent to track with Control Tower"""
    
    def __init__(self, agent: PydanticAgent, name: str, **tower_kwargs):
        self.agent = agent
        self.tower = ControlTowerAgent(name=name, **tower_kwargs)
        
    def start_monitoring(self):
        """Start control tower monitoring"""
        self.tower.start()
        return self
    
    def __enter__(self):
        self.start_monitoring()
        return self
    
    def __exit__(self, *args):
        self.tower.stop()
    
    async def run(self, *args, **kwargs):
        """Run agent and track tasks"""
        self.tower.active_tasks = 1
        try:
            result = await self.agent.run(*args, **kwargs)
            return result
        finally:
            self.tower.active_tasks = 0

# Usage
from pydantic_ai import Agent

pydantic_agent = Agent('openai:gpt-4')

with MonitoredPydanticAgent(
    pydantic_agent, 
    name="pydantic-qa-bot",
    agent_type="pydantic_ai",
    version="1.0",
    framework="pydantic_ai",
    capabilities=["qa", "summarization"]
):
    result = await pydantic_agent.run("What is RAG?")
```

---

## API Reference

### **POST /register**

Register an agent with the control tower.

**Request Body:**
```json
{
  "name": "string (required)",
  "agent_type": "string (required, e.g., 'worker', 'langraph', 'crewai')",
  "version": "string (required, e.g., '1.0.0')",
  "framework": "string (required, e.g., 'langraph', 'crewai', 'pydantic_ai')",
  "capabilities": ["string (optional, list of agent capabilities)"],
  "hostname": "string (optional, defaults to socket.gethostname())",
  "pid": "integer (optional, defaults to current process PID)"
}
```

**Response:**
```json
{
  "id": "uuid",
  "name": "string",
  "agent_type": "string",
  "version": "string",
  "framework": "string",
  "hostname": "string",
  "pid": "integer",
  "capabilities": ["string"],
  "status": "starting|healthy|busy|offline",
  "cpu_percent": "float|null",
  "memory_percent": "float|null",
  "active_tasks": "integer",
  "started_at": "ISO-8601 timestamp",
  "last_heartbeat_at": "ISO-8601 timestamp|null"
}
```

---

### **POST /heartbeat/{agent_id}**

Send a heartbeat to keep agent marked as online.

**Path Parameter:**
- `agent_id`: UUID returned from `/register`

**Request Body:**
```json
{
  "status": "starting|healthy|busy|offline (optional, defaults to 'healthy')",
  "cpu_percent": "float (optional)",
  "memory_percent": "float (optional)",
  "active_tasks": "integer (optional, defaults to 0)"
}
```

**Response:** 200 OK with updated agent object

---

### **POST /unregister/{agent_id}**

Gracefully unregister an agent. (Optional but recommended)

**Path Parameter:**
- `agent_id`: UUID returned from `/register`

**Response:** 204 No Content

---

## Status Codes & Error Handling

| Code | Meaning |
|------|---------|
| 200 | Success |
| 404 | Agent not found (invalid agent_id) |
| 422 | Validation error (missing required fields) |
| 500 | Server error |

**Client-side error handling:**
```python
import requests

try:
    response = requests.post(
        f"{control_tower_url}/heartbeat/{agent_id}",
        json=payload,
        timeout=5
    )
    response.raise_for_status()
except requests.ConnectionError:
    print("Control tower is offline - continuing without monitoring")
except requests.Timeout:
    print("Control tower heartbeat timeout - retrying next cycle")
except Exception as e:
    print(f"Heartbeat failed: {e} - continuing anyway")
```

**Important:** Heartbeat failures should NOT crash your agent. Log them and continue.

---

## Best Practices

### **1. Use Unique, Descriptive Names**

```python
# BAD - Generic names from multiple setups will collide
name="agent"
name="worker"

# GOOD - Include framework/purpose/environment
name="langraph-research-agent-prod"
name="crewai-data-processor-dev"
name="pydantic-qa-bot-v2"
```

### **2. Set Correct `agent_type` and `framework`**

```python
# These help users identify agent types in dashboard
agent_type="worker"      # What it does
framework="langraph"     # What it runs on

# Common values:
# agent_type: "worker", "supervisor", "researcher", "executor", "controller"
# framework: "langraph", "crewai", "pydantic_ai", "autogen", "custom"
```

### **3. Always Call `stop()` or Unregister**

```python
try:
    agent.start()
    # ... do work ...
finally:
    agent.stop()  # Ensures graceful cleanup
```

Or use context managers:
```python
with ControlTowerAgent(name="agent", ...) as agent:
    # ... work ...
    pass  # Auto cleanup
```

### **4. Handle Heartbeat Failures Gracefully**

```python
# DO NOT do this:
try:
    send_heartbeat()
except Exception as e:
    raise e  # ❌ Crashes agent

# DO this instead:
try:
    send_heartbeat()
except Exception as e:
    logger.warning(f"Heartbeat failed: {e}")  # ✓ Continues
```

### **5. Estimate `active_tasks` Reasonably**

```python
# Use task queue length or similar
task_queue = deque([...])

# Before doing work
tower.active_tasks = len(task_queue)

# While processing
tower.active_tasks = max(0, len(task_queue) - 1)

# After done
tower.active_tasks = 0
```

### **6. Provide Meaningful Capabilities**

```python
# Describes what this agent can do
capabilities=[
    "web_search",
    "data_analysis", 
    "report_generation",
    "email_sending"
]
```

---

## Environment Variables

Agents can optionally read the control tower URL from environment:

```python
import os

control_tower_url = os.getenv(
    "CONTROL_TOWER_URL",
    "http://localhost:8000"
)

agent = ControlTowerAgent(
    name="my-agent",
    ...,
    control_tower_url=control_tower_url
)
```

**Users can then:**
```bash
export CONTROL_TOWER_URL=http://production-tower:8000
python my_agent.py
```

---

## Troubleshooting

### **"Agent not found" on heartbeat**
- Agent registration failed (check `/register` response)
- Saved wrong `agent_id`
- Time skew between agent and server

### **"Connection refused"**
- Control tower not running on `http://localhost:8000`
- Check `CONTROL_TOWER_URL` environment variable
- Verify network connectivity

### **Agent shows "offline" but is running**
- Heartbeat is failing (usually network issue)
- Heartbeat thread crashed (check logs)
- Interval > timeout_seconds (currently 15 seconds)

### **Multiple agents with same name**
- Each gets unique UUID (that's fine!)
- But dashboard may show duplicates
- Use unique names per setup (see "Best Practices" section)

---

## Examples for Popular Frameworks

### **LangGraph**
See `Path 1` above - just wrap and go!

### **CrewAI**
See `Path 2` above - make HTTP calls or use wrapper

### **PydanticAI**
See `Path 3` above - framework wrapper pattern

### **Custom Agents**
Use `Path 2` - minimal HTTP calls required

### **Non-Python (Node.js, Go, Rust, etc.)**
```bash
# Register
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{"name":"my-agent","agent_type":"custom",...}'

# Heartbeat loop (pseudo-code)
setInterval(() => {
  fetch('http://localhost:8000/heartbeat/AGENT_ID', {
    method: 'POST',
    body: JSON.stringify({
      status: 'busy',
      cpu_percent: process.cpuUsage().system * 100,
      active_tasks: taskQueue.length
    })
  })
}, 3000)
```

---

## Summary: Quick Checklist

- [ ] Call `/register` once at startup, save the returned `id`
- [ ] Send `/heartbeat/{id}` every ~3 seconds (or use SDK)
- [ ] Call `/unregister/{id}` on shutdown (or let SDK handle it)
- [ ] Use unique, descriptive agent names
- [ ] Handle heartbeat failures gracefully (don't crash)
- [ ] Set reasonable `active_tasks` count
- [ ] Specify framework and agent_type for clarity

That's all users need to do! 🚀
