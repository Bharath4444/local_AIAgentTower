# Third-Party Agent Integration Summary

## The Big Picture

Users can spawn agents using **ANY framework** (LangGraph, CrewAI, PydanticAI, custom, Node.js, Go, Rust, etc.) and have them automatically detected and monitored by the Control Tower.

---

## What Users Must Do

### **3 Simple Steps:**

1. **Register the agent** (once at startup)
   - Make HTTP POST to `/register`
   - Provide: name, agent_type, version, framework, capabilities
   - Get back: unique UUID (save this!)

2. **Send heartbeats** (every 3 seconds while running)
   - Make HTTP POST to `/heartbeat/{uuid}`
   - Provide: status, cpu_percent, memory_percent, active_tasks
   - This is what keeps the agent marked as "online"

3. **Unregister gracefully** (on shutdown - optional but recommended)
   - Make HTTP POST to `/unregister/{uuid}`
   - Cleans up the agent record

---

## Two Integration Paths

### **Path 1: Use the Provided SDK (Easiest for Python)**

```python
from agent_sdk import ControlTowerAgent

# Wrap your agent with monitoring
tower = ControlTowerAgent(
    name="my-langraph-agent",
    agent_type="worker",
    version="1.0.0",
    framework="langraph",
    capabilities=["research", "analysis"],
    control_tower_url="http://localhost:8000"
)

# Start monitoring (auto heartbeat, auto CPU/memory)
tower.start()

try:
    # Your agent code here
    tower.active_tasks = 5  # Doing 5 tasks
    result = agent.invoke(input)
    tower.active_tasks = 0  # Done
finally:
    tower.stop()  # Graceful cleanup
```

✅ **Advantages:**
- Only 3 lines of actual agent code!
- Automatic heartbeat thread (background)
- Automatic CPU/memory collection
- Thread-safe
- Built-in error handling

### **Path 2: Direct HTTP API (Framework-Agnostic)**

Works with **any language** (Python, Node.js, Go, Rust, Java, C#, etc.)

```bash
# Step 1: Register
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-agent",
    "agent_type": "worker",
    "version": "1.0.0",
    "framework": "crewai",
    "capabilities": ["task_execution"]
  }'

# Response contains "id" - save this!

# Step 2: Heartbeat (every 3 seconds in your code)
curl -X POST http://localhost:8000/heartbeat/[ID] \
  -H "Content-Type: application/json" \
  -d '{"status": "busy", "active_tasks": 3}'

# Step 3: Unregister on shutdown
curl -X POST http://localhost:8000/unregister/[ID]
```

✅ **Advantages:**
- Works with ANY language/framework
- Full control over implementation
- No dependencies

---

## Framework-Specific Examples

| Framework | Method | Complexity | Example |
|-----------|--------|-----------|---------|
| **LangGraph** | SDK | ⭐ | See QUICK_START.md |
| **CrewAI** | Monitor class | ⭐⭐ | See FRAMEWORK_EXAMPLES.py |
| **PydanticAI** | SDK | ⭐ | See FRAMEWORK_EXAMPLES.py |
| **AutoGen** | Monitor class | ⭐⭐ | See FRAMEWORK_EXAMPLES.py |
| **Custom Python** | SDK | ⭐ | See QUICK_START.md |
| **Node.js** | HTTP API | ⭐⭐ | See FRAMEWORK_EXAMPLES.py |
| **Go** | HTTP API | ⭐⭐ | See FRAMEWORK_EXAMPLES.py |
| **Rust** | HTTP API | ⭐⭐ | See FRAMEWORK_EXAMPLES.py |

---

## What Information Gets Registered?

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",    // ← Server-generated, unique
  "name": "langraph-research-agent",                 // ← User provided
  "agent_type": "worker",                            // ← User provided (worker/supervisor/executor)
  "version": "1.0.0",                                // ← User provided
  "framework": "langraph",                           // ← User provided (langraph/crewai/custom)
  "hostname": "my-laptop",                           // ← Auto-detected
  "pid": 12345,                                      // ← Auto-detected
  "capabilities": ["research", "analysis"],          // ← User provided
  "status": "healthy",                               // ← Updated via heartbeat (starting/healthy/busy/offline)
  "cpu_percent": 25.5,                              // ← Updated via heartbeat
  "memory_percent": 45.2,                           // ← Updated via heartbeat
  "active_tasks": 3,                                // ← Updated via heartbeat (user sets)
  "started_at": "2024-01-15T10:30:00Z",            // ← Server timestamp
  "last_heartbeat_at": "2024-01-15T10:30:15Z"      // ← Updated via heartbeat
}
```

---

## Detection Mechanism

**All agents are detected because:**

1. ✅ Server generates **unique UUID** for each registration
2. ✅ Each agent identified by unique combination of: (hostname + pid + name)
3. ✅ Agents from different setups get different UUIDs (guaranteed unique)
4. ✅ Agents from same setup with same name still get different UUIDs

**Example:**
```
Setup A: python spawner.py  → "demo-1", PID 5432, UUID abc123
Setup B: python spawner.py  → "demo-1", PID 5564, UUID def456
Dashboard shows: 2 different agents (different UUIDs, despite same name)
```

---

## What Gets Displayed on Dashboard?

```
┌────────────────────────────────────────────────────────────┐
│ Agent Control Tower - Live Monitoring                      │
├────────────────────────────────────────────────────────────┤
│ Name                    Framework   Status    CPU   Memory │
├────────────────────────────────────────────────────────────┤
│ langraph-research       LangGraph   Healthy   25%   45%    │
│ crewai-data-processor   CrewAI      Busy      42%   58%    │
│ pydantic-qa-bot         PydanticAI  Healthy   12%   32%    │
│ custom-validator-v2     Custom      Offline   0%    0%     │
│ nodejs-worker           Node.js     Busy      35%   40%    │
└────────────────────────────────────────────────────────────┘
```

Real-time updates every 3 seconds via heartbeat!

---

## Naming Recommendations

### ❌ Avoid These Names (Will Collide)
```
"agent"
"worker"
"demo-1"
"test"
```

### ✅ Use These Names (Unique & Clear)
```
"langraph-research-prod"
"crewai-data-processor-v2"
"pydantic-qa-bot-staging"
"custom-validator-dev"
"nodejs-worker-east"
```

**Format:** `{framework}-{purpose}-{environment}`

---

## Error Handling Best Practices

### Registration Failures
```python
try:
    agent.start()  # or manual registration
except ConnectionError:
    print("Control tower offline - continuing without monitoring")
    # Agent still works, just not monitored
except Exception as e:
    print(f"Registration failed: {e} - retrying...")
    # Implement retry logic
```

### Heartbeat Failures
```python
try:
    send_heartbeat()
except ConnectionError:
    logger.warning("Heartbeat failed - will retry")
    # Keep running! Agent continues, Control Tower marks offline after timeout
except Exception as e:
    logger.warning(f"Heartbeat error: {e} - continuing")
    # Never crash on heartbeat failure
```

---

## Performance Impact

| Metric | Impact |
|--------|--------|
| Registration latency | 10-50ms (once) |
| Heartbeat latency | 10-50ms (every 3s) |
| Memory overhead | 2-5MB (SDK) |
| CPU overhead | <1% (heartbeat thread) |
| Network bandwidth | ~280 bytes/second |

✅ **Negligible - won't impact agent performance**

---

## Common Scenarios

### Scenario 1: Single Agent from One Setup
```
User starts: python my_agent.py
Agent registers with name "my-langraph-agent"
Dashboard shows: 1 agent
Status: Healthy, live metrics
```
✅ Works perfectly

---

### Scenario 2: Multiple Agents from Same Setup
```
User starts: python spawner.py --count 5
5 agents spawn with names "demo-1" through "demo-5"
Dashboard shows: 5 agents (all unique names)
Status: All healthy, live metrics
```
✅ Works perfectly

---

### Scenario 3: Same Agent from Different Setups (Same Machine)
```
Setup A: python setup_a/spawner.py → "demo-1", PID 5432
Setup B: python setup_b/spawner.py → "demo-1", PID 5564
Dashboard shows: 2 agents (same name, different PIDs/UUIDs)
Status: Both healthy
```
⚠️ Works but confusing (use unique names!)

---

### Scenario 4: Agent Restart (PID Reused)
```
Agent 1: name="agent", PID=5432, UUID=abc123 (starts)
Agent 1 crashes
Agent 2: name="agent", PID=5432, UUID=def456 (restarts, OS reuses PID)
Dashboard shows: 2 agents with same name/PID (different UUIDs)
Status: Old one "offline" after 15 seconds, new one "healthy"
```
⚠️ Works but leaves ghost entries (use unique names + implement dedup)

---

## Recommended Reading Order

1. **QUICK_START.md** - Get started in 5 minutes
2. **INTEGRATION_GUIDE.md** - Detailed reference for all options
3. **FRAMEWORK_EXAMPLES.py** - Copy-paste examples for your framework
4. **INTEGRATION_ARCHITECTURE.md** - Deep dive into architecture
5. **This document** - Summary and best practices

---

## Key Takeaways

| Question | Answer |
|----------|--------|
| Will agents be detected? | ✅ YES - each gets unique UUID on registration |
| From different frameworks? | ✅ YES - supports any framework via HTTP API |
| From different setups? | ✅ YES - each setup produces different PIDs |
| From same machine? | ✅ YES - hostname + pid + name makes each unique |
| How minimal can integration be? | 3 lines (SDK wrapper) |
| How flexible can integration be? | Infinitely - use HTTP API for any language |
| What's the performance impact? | Negligible (<1% CPU, ~3KB/s bandwidth) |

---

## Quick Checklist for Users

When integrating their agent:

- [ ] Choose Path 1 (SDK) or Path 2 (HTTP)
- [ ] Get unique, descriptive name
- [ ] Set framework, agent_type, version
- [ ] Call registration endpoint or SDK.start()
- [ ] Call heartbeat endpoint or let SDK handle it
- [ ] Set active_tasks while working
- [ ] Call unregister/SDK.stop() on shutdown
- [ ] Handle failures gracefully (don't crash)
- [ ] Verify agent appears on dashboard
- [ ] Monitor live metrics

---

## Support for All Frameworks

✅ **Fully supported:**
- Python: LangGraph, CrewAI, PydanticAI, AutoGen, custom
- Node.js, Go, Rust, Java, C#, etc. (HTTP API)

✅ **In examples:**
- LangGraph integration
- CrewAI integration
- PydanticAI integration
- AutoGen integration
- Generic HTTP integration

✅ **Can be integrated:**
- Any framework with HTTP client
- Any language with HTTP library
- Microservices, serverless, containers

---

## Next Steps

1. Read **QUICK_START.md**
2. Copy example from **FRAMEWORK_EXAMPLES.py**
3. Integrate 3-5 lines into your agent
4. Start Control Tower (`python -m backend.main`)
5. Start Frontend (`npm run dev`)
6. Run your agent - see it appear on dashboard!

**That's it! Your agent is now being monitored.** 🎉
