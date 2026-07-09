# Integration Checklist for Third-Party Agents

## Step-by-Step: Getting Your Agent Monitored

### Phase 1: Planning (5 minutes)

- [ ] **Identify your framework**
  - LangGraph? CrewAI? PydanticAI? Custom? Node.js?
  - See THIRD_PARTY_INTEGRATION_SUMMARY.md for your framework

- [ ] **Choose integration path**
  - Python + want minimal code? → **Path 1: SDK** (3 lines)
  - Want full control or non-Python? → **Path 2: HTTP** (15-50 lines)

- [ ] **Prepare agent metadata**
  - Name: `{framework}-{purpose}-{env}` (e.g., "langraph-research-prod")
  - Agent type: worker, supervisor, executor, researcher, etc.
  - Version: semantic (e.g., "1.0.0")
  - Capabilities: list of things it can do (e.g., ["search", "analysis"])

---

### Phase 2: Integration (5-30 minutes)

#### If using **Path 1: SDK** (Python only)

- [ ] Copy `agent_sdk/agent_sdk.py` to your project (or import from folder)

- [ ] Add import:
  ```python
  from agent_sdk import ControlTowerAgent
  ```

- [ ] Create wrapper before your main agent code:
  ```python
  tower = ControlTowerAgent(
      name="my-agent-name",
      agent_type="worker",
      version="1.0.0",
      framework="langraph",  # your framework
      capabilities=["task1", "task2"],
      control_tower_url="http://localhost:8000"
  )
  ```

- [ ] Start monitoring:
  ```python
  tower.start()
  ```

- [ ] During execution, update task count:
  ```python
  tower.active_tasks = 5  # Doing 5 tasks
  # ... do work ...
  tower.active_tasks = 0  # Done
  ```

- [ ] Stop on exit:
  ```python
  tower.stop()
  ```
  Or use try/finally to ensure cleanup

- [ ] ✅ Done! Your agent is monitored

#### If using **Path 2: HTTP API** (Any language)

- [ ] At startup, POST to `/register`:
  ```bash
  curl -X POST http://localhost:8000/register \
    -H "Content-Type: application/json" \
    -d '{
      "name": "my-agent",
      "agent_type": "worker",
      "version": "1.0.0",
      "framework": "nodejs",
      "capabilities": ["task1", "task2"]
    }'
  ```

- [ ] Save the returned `id` from response

- [ ] Every 3 seconds, POST to `/heartbeat/{id}`:
  ```bash
  curl -X POST http://localhost:8000/heartbeat/{ID} \
    -H "Content-Type: application/json" \
    -d '{
      "status": "busy",
      "cpu_percent": 25.5,
      "memory_percent": 45.2,
      "active_tasks": 3
    }'
  ```

- [ ] On shutdown, POST to `/unregister/{id}`:
  ```bash
  curl -X POST http://localhost:8000/unregister/{ID}
  ```

- [ ] Implement in your language's HTTP library
  - Python: use `requests` library
  - Node.js: use `fetch` or `axios`
  - Go: use `net/http`
  - Rust: use `reqwest`
  - etc.

- [ ] ✅ Done! Your agent is monitored

---

### Phase 3: Verification (2-5 minutes)

- [ ] **Start Control Tower**
  ```bash
  # Terminal 1: Backend
  cd backend
  python -m main
  # Should see: "Uvicorn running on http://0.0.0.0:8000"
  ```

- [ ] **Start Frontend** (in another terminal)
  ```bash
  # Terminal 2: Frontend
  cd frontend
  npm run dev
  # Should see: "Local: http://localhost:5173"
  ```

- [ ] **Start Your Agent** (in third terminal)
  ```bash
  # Terminal 3: Your agent
  python my_agent.py
  # Or: node my_agent.js
  # Or: go run my_agent.go
  # etc.
  ```

- [ ] **Check Dashboard**
  - Open browser: `http://localhost:5173`
  - Should see your agent listed
  - Status should show "healthy" or "busy"
  - CPU/Memory should update every 3 seconds

- [ ] ✅ **Success!** Your agent is being monitored

---

### Phase 4: Fine-Tuning (Optional)

- [ ] **Optimize agent name**
  - If name collides with other agents, make it unique
  - Include framework, purpose, environment

- [ ] **Add error handling**
  - Registration failures: log and continue without monitoring
  - Heartbeat failures: log warning and continue (don't crash)

- [ ] **Set meaningful capabilities**
  - Describe what your agent can actually do
  - Helps other users understand at a glance

- [ ] **Verify task tracking**
  - Set `active_tasks` accurately
  - Check it updates on dashboard

- [ ] **Test graceful shutdown**
  - Verify `stop()` or `/unregister` is called
  - Agent should disappear from dashboard after ~5 seconds

---

## Framework-Specific Quick Start

### LangGraph
```python
from agent_sdk import ControlTowerAgent
from langgraph.graph import StateGraph

tower = ControlTowerAgent(name="langraph-agent", framework="langraph", ...)
tower.start()

workflow = StateGraph(...)
app = workflow.compile()
result = app.invoke(input)

tower.stop()
```

### CrewAI
```python
from agent_sdk import ControlTowerAgent
from crewai import Crew

tower = ControlTowerAgent(name="crewai-team", framework="crewai", ...)
tower.start()

tower.active_tasks = len(crew.tasks)
result = crew.kickoff()
tower.active_tasks = 0

tower.stop()
```

### PydanticAI
```python
from agent_sdk import ControlTowerAgent
from pydantic_ai import Agent

tower = ControlTowerAgent(name="pydantic-agent", framework="pydantic_ai", ...)
tower.start()

agent = Agent(model="openai:gpt-4")
result = await agent.run("query")

tower.stop()
```

### Custom Python
```python
from agent_sdk import ControlTowerAgent

tower = ControlTowerAgent(name="custom-agent", framework="custom", ...)
tower.start()

# Your agent code
tower.active_tasks = task_count
# Process tasks
tower.active_tasks = 0

tower.stop()
```

### Node.js
See FRAMEWORK_EXAMPLES.py for full example with fetch/axios

### Go
See FRAMEWORK_EXAMPLES.py for full example with net/http

---

## Troubleshooting

### Agent doesn't appear on dashboard
- [ ] Check `/register` HTTP call succeeded (status 200)
- [ ] Verify returned `id` is being used
- [ ] Check control tower is running (`http://localhost:8000/agents`)
- [ ] Check frontend is running (`http://localhost:5173`)

### Agent shows "offline"
- [ ] Heartbeat calls are failing
- [ ] Check network connectivity
- [ ] Check control tower URL is correct
- [ ] Check firewall isn't blocking port 8000

### "Agent not found" error on heartbeat
- [ ] Wrong `id` from registration
- [ ] Agent was unregistered
- [ ] Check registration returned proper response

### Multiple agents with same name
- [ ] Each gets unique UUID (that's fine)
- [ ] But use unique names to avoid confusion
- [ ] See naming recommendations in summary doc

### Registration timeout
- [ ] Control tower not running
- [ ] Control tower not accessible (network issue)
- [ ] Firewall blocking port 8000

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Agent not showing | Check registration response, verify control tower running |
| Agent offline after 15s | Heartbeat failing (check network), restart agent |
| Can't import agent_sdk | Copy agent_sdk folder to your project or add to path |
| Heartbeat crashing agent | Wrap in try/except, log warning, continue |
| Multiple same-name agents | Use unique names per setup |

---

## Success Criteria

✅ Your integration is successful when:

1. [ ] Agent registers without errors
2. [ ] Agent appears on dashboard within 5 seconds
3. [ ] Status shows "healthy" or "busy" (not "starting")
4. [ ] CPU and memory values update every 3 seconds
5. [ ] `active_tasks` count updates when you set it
6. [ ] Agent disappears from dashboard after graceful shutdown
7. [ ] No errors in browser console or terminal

---

## Next Steps

Once integration is complete:

1. **Monitor your agent** - Watch it on dashboard
2. **Tweak integration** - Add logging, error handling
3. **Scale up** - Run multiple agents, multiple frameworks
4. **Customize** - Modify dashboard to show custom metrics
5. **Deploy** - Move to production (add authentication!)

---

## Documentation Reference

- **QUICK_START.md** - Get started fast
- **INTEGRATION_GUIDE.md** - Complete reference
- **FRAMEWORK_EXAMPLES.py** - Copy-paste code
- **THIRD_PARTY_INTEGRATION_SUMMARY.md** - Architecture overview
- **INTEGRATION_ARCHITECTURE.md** - Deep dive

---

## Estimated Time

| Phase | Time | Difficulty |
|-------|------|-----------|
| Planning | 5 min | Easy |
| SDK Integration | 5 min | Easy |
| HTTP Integration | 15-30 min | Medium |
| Verification | 5 min | Easy |
| Fine-tuning | Optional | Easy |
| **Total** | **20-40 min** | **Easy to Medium** |

---

## Need Help?

1. Check docs: INTEGRATION_GUIDE.md
2. See examples: FRAMEWORK_EXAMPLES.py
3. Read summary: THIRD_PARTY_INTEGRATION_SUMMARY.md
4. Check troubleshooting above
5. Verify control tower is running and accessible

Good luck! 🚀
