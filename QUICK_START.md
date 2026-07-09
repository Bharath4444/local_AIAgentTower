# Quick Start: Registering Third-Party Agents

## TL;DR - 30 Second Integration

### For Python Agents (Any Framework)

```python
# 1. Import the SDK
from agent_sdk import ControlTowerAgent

# 2. Wrap your agent
tower = ControlTowerAgent(
    name="my-agent-name",
    agent_type="worker",
    version="1.0.0",
    framework="langraph",  # or "crewai", "pydantic_ai", "custom"
    capabilities=["task1", "task2"]
)

# 3. Start monitoring
tower.start()

# 4. Update task count while working
tower.active_tasks = 5  # Working on 5 tasks
# ... do your work ...
tower.active_tasks = 0  # Done

# 5. Stop when done
tower.stop()
```

**That's it!** Your agent now shows on the dashboard. ✅

---

## For Non-Python Agents

```bash
# 1. Register on startup
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-nodejs-agent",
    "agent_type": "worker",
    "version": "1.0.0",
    "framework": "nodejs",
    "capabilities": ["task1", "task2"]
  }'

# Save the returned "id" from response

# 2. Send heartbeat every 3 seconds (in your code)
curl -X POST http://localhost:8000/heartbeat/UUID_FROM_STEP_1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "busy",
    "cpu_percent": 25.5,
    "memory_percent": 45.2,
    "active_tasks": 3
  }'

# 3. Unregister on shutdown
curl -X POST http://localhost:8000/unregister/UUID_FROM_STEP_1
```

---

## What Do Users Need to Do?

### **Minimum (3 things)**

1. **Call `/register` endpoint once at startup**
   - Provide: `name`, `agent_type`, `version`, `framework`, `capabilities`
   - Get back: `id` (save this!)

2. **Send `/heartbeat/{id}` every 3 seconds while running**
   - Provide: `status`, `cpu_percent`, `memory_percent`, `active_tasks`
   - This is what keeps agent marked as "online"

3. **Call `/unregister/{id}` on shutdown** (optional but recommended)

### **Optional (nice to have)**

- Set meaningful `active_tasks` count
- Provide `capabilities` list
- Handle registration/heartbeat failures gracefully

---

## Common Patterns by Framework

### LangGraph
```python
from agent_sdk import ControlTowerAgent
tower = ControlTowerAgent(name="langraph-agent", framework="langraph", ...)
tower.start()
# your langgraph code
tower.stop()
```

### CrewAI
```python
from agent_sdk import ControlTowerAgent
tower = ControlTowerAgent(name="crewai-team", framework="crewai", ...)
tower.start()
crew = Crew(agents=[...], tasks=[...])
tower.active_tasks = len(crew.tasks)
result = crew.kickoff()
tower.stop()
```

### PydanticAI
```python
from agent_sdk import ControlTowerAgent
tower = ControlTowerAgent(name="pydantic-agent", framework="pydantic_ai", ...)
tower.start()
await agent.run("query")
tower.stop()
```

### Custom
```python
from agent_sdk import ControlTowerAgent
tower = ControlTowerAgent(name="custom-agent", framework="custom", ...)
tower.start()
# your code
tower.active_tasks = current_task_count
tower.stop()
```

### Non-Python (Node.js, Go, Rust, etc.)
Make HTTP calls directly (see "For Non-Python Agents" section above)

---

## What Info Should Users Provide?

| Field | Required | Example | Notes |
|-------|----------|---------|-------|
| `name` | ✓ | `"my-research-bot"` | Should be unique per setup |
| `agent_type` | ✓ | `"worker"`, `"supervisor"` | What it does |
| `version` | ✓ | `"1.0.0"` | Semantic version |
| `framework` | ✓ | `"langraph"`, `"crewai"` | What it runs on |
| `capabilities` | ✗ | `["search", "analysis"]` | What agent can do |
| `hostname` | ✗ | Auto-detected | Where it runs |
| `pid` | ✗ | Auto-detected | Process ID |

---

## Naming Best Practices

### Use Unique, Descriptive Names

```python
# ❌ BAD (will collide across different setups)
name="agent"
name="worker"
name="demo-1"

# ✅ GOOD (clear and unique)
name="langraph-research-prod"
name="crewai-data-processor-v2"
name="pydantic-qa-stage"
name="custom-validator-dev"
```

**Format:** `{framework}-{purpose}-{environment}`

---

## What Happens After Registration?

```
User's code              Control Tower              Dashboard
     |                        |                          |
     | POST /register         |                          |
     |---------------------->|                          |
     | <- agent_id            |                          |
     |                        | Creates agent record    |
     |                        | Status: "starting"      |
     |                        |--------------------->  Show agent
     |                        |                          |
     | (heartbeat loop)       |                          |
     | every 3 seconds        |                          |
     |---------------------->| Update metrics          |
     |                        | Update last_heartbeat   |
     |                        |--------------------->  Live update
     |                        |                          |
     | POST /unregister       |                          |
     |---------------------->|                          |
     |                        | Delete agent record    |
     |                        |--------------------->  Agent removed
```

---

## Error Handling

### Heartbeat Failures Should NOT Crash Agent

```python
# ❌ DON'T DO THIS
try:
    requests.post(f"{url}/heartbeat/{id}", ...)
except Exception:
    raise  # Crashes your agent!

# ✅ DO THIS
try:
    requests.post(f"{url}/heartbeat/{id}", ...)
except Exception as e:
    logger.warning(f"Heartbeat failed: {e}")  # Continue anyway
```

### Registration Failures

```python
# Handle gracefully
try:
    agent.start()
except Exception as e:
    logger.error(f"Failed to register: {e}")
    logger.info("Continuing without monitoring")
    # Start agent anyway, without monitoring
```

---

## Dashboard View

After registration, agents appear like this:

```
┌─────────────────────────────────────────────────────────┐
│ Agent Control Tower                                      │
├─────────────────────────────────────────────────────────┤
│ Name                  Type      Version  Status   CPU    │
├─────────────────────────────────────────────────────────┤
│ langraph-research     worker    1.0.0   healthy  25.2%  │
│ crewai-data-proc      crew      2.1.0   busy     45.8%  │
│ pydantic-qa-bot       qa        1.0.0   healthy  12.1%  │
│ custom-validator      worker    0.9.0   offline  0%     │
└─────────────────────────────────────────────────────────┘
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Agent not showing on dashboard | Check `/register` returned a valid ID, check `agent_type` is set |
| Agent shows "offline" | Heartbeat is failing (check network), restart agent |
| "Agent not found" error | Wrong `agent_id` in heartbeat, agent was unregistered |
| Multiple agents with same name | That's OK! Each gets unique ID. But use unique names per setup |
| Connection refused | Control tower not running on `http://localhost:8000` |

---

## Full Example

```python
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "agent_sdk"))

from agent_sdk import ControlTowerAgent
from langgraph.graph import StateGraph
from typing import TypedDict


class State(TypedDict):
    query: str
    result: str


# Create your agent
workflow = StateGraph(State)
workflow.add_node("process", lambda s: {"result": f"Processed: {s['query']}"})
workflow.add_edge("__start__", "process")
workflow.add_edge("process", "__end__")
app = workflow.compile()

# Wrap with monitoring
tower = ControlTowerAgent(
    name="langraph-research-agent",
    agent_type="researcher",
    version="1.0.0",
    framework="langraph",
    capabilities=["research", "analysis"],
    control_tower_url="http://localhost:8000"
)

# Start monitoring
tower.start()

try:
    # Do your work
    queries = ["What is AI?", "What is ML?"]
    tower.active_tasks = len(queries)
    
    for query in queries:
        result = app.invoke({"query": query})
        print(f"Query: {query}\nResult: {result['result']}\n")
    
    tower.active_tasks = 0

finally:
    # Cleanup
    tower.stop()
```

That's all! 🎉

---

## Next Steps

1. **Copy the `agent_sdk` folder** to your project (or install as package)
2. **Import `ControlTowerAgent`** in your agent code
3. **Call `start()` on startup, `stop()` on shutdown**
4. **Set `active_tasks` while working**
5. **Check the dashboard** at `http://localhost:5173`

For more details, see `INTEGRATION_GUIDE.md`
