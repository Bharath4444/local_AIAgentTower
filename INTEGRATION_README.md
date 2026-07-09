# Third-Party Agent Integration - Complete Guide

## ✅ Quick Answer to Your Question

**Can users spawn agents from different frameworks (LangGraph, CrewAI, PydanticAI, etc.) and have them monitored?**

### YES! ✅

Users can integrate **any agent framework** using one of two methods:

1. **Python SDK** (easiest): 3-5 lines of code
2. **HTTP API** (universal): Works with any language

All agents get:
- ✅ Unique UUID on registration (guaranteed unique)
- ✅ Real-time status on dashboard
- ✅ Live CPU/memory metrics
- ✅ Active task tracking
- ✅ Offline detection (15 seconds after heartbeat stops)

---

## 📚 Documentation Structure

### **START HERE:**
1. **QUICK_START.md** ← Read this first (5 min)
   - Minimal integration for common frameworks
   - Copy-paste examples

2. **INTEGRATION_CHECKLIST.md** ← Follow this to integrate (20-40 min)
   - Step-by-step checklist
   - Troubleshooting

### **DETAILED REFERENCE:**
3. **THIRD_PARTY_INTEGRATION_SUMMARY.md** ← Architecture overview
   - How detection works
   - Error handling
   - Performance impact

4. **INTEGRATION_GUIDE.md** ← Complete API reference
   - Detailed endpoint documentation
   - All integration paths
   - Best practices

5. **INTEGRATION_ARCHITECTURE.md** ← Deep technical dive
   - Decision trees
   - Architecture diagrams
   - Framework comparison table

### **CODE EXAMPLES:**
6. **FRAMEWORK_EXAMPLES.py** ← Copy-paste code
   - LangGraph example
   - CrewAI example
   - PydanticAI example
   - AutoGen example
   - Node.js example
   - Go example
   - Generic HTTP example

---

## 🎯 What Users Need to Know

### **Minimum Integration (3 Steps)**

1. **Register agent** once at startup
   ```python
   tower = ControlTowerAgent(name="my-agent", ...)
   tower.start()
   ```

2. **Send heartbeats** every 3 seconds (automatic with SDK)
   - Keeps agent marked as "online"

3. **Unregister** gracefully on shutdown
   ```python
   tower.stop()
   ```

### **That's It!** Agent appears on dashboard, live metrics update

---

## 🚀 Integration Paths

### **Path 1: Python SDK** (Recommended for Python)
```python
from agent_sdk import ControlTowerAgent

tower = ControlTowerAgent(
    name="langraph-research-agent",
    agent_type="worker",
    version="1.0.0",
    framework="langraph",
    capabilities=["research", "analysis"]
)

tower.start()
# ... your agent code ...
tower.stop()
```

✅ Easiest (3-5 lines)
✅ Automatic heartbeat
✅ Automatic CPU/memory
✅ Error handling built-in

### **Path 2: HTTP API** (Universal, any language)
```bash
# Register
curl -X POST http://localhost:8000/register \
  -d '{"name":"agent","framework":"crewai",...}'

# Heartbeat (every 3 seconds)
curl -X POST http://localhost:8000/heartbeat/{ID} \
  -d '{"status":"busy","active_tasks":3}'

# Unregister
curl -X POST http://localhost:8000/unregister/{ID}
```

✅ Works with any language
✅ Full control
✅ More code (~20-50 lines)

---

## 🔍 Supported Frameworks

### **Python**
- ✅ LangGraph (use SDK)
- ✅ CrewAI (use Monitor class)
- ✅ PydanticAI (use SDK)
- ✅ AutoGen (use Monitor class)
- ✅ Langchain (use SDK)
- ✅ Custom agents (use SDK)

### **Other Languages**
- ✅ Node.js (use HTTP API)
- ✅ Go (use HTTP API)
- ✅ Rust (use HTTP API)
- ✅ Java (use HTTP API)
- ✅ C# (use HTTP API)
- ✅ Any with HTTP client (use HTTP API)

---

## 📊 What Gets Displayed

After registration, agents appear on dashboard with:

```
Name                  Framework   Status    CPU   Memory  Tasks  Uptime
───────────────────────────────────────────────────────────────────────
langraph-research     LangGraph   Healthy   25%   45%     0      5:23
crewai-team          CrewAI      Busy      42%   58%     3      2:15
pydantic-qa-bot      PydanticAI  Healthy   12%   32%     0      8:45
nodejs-worker        Node.js     Offline   0%    0%      0      crashed
```

Updates every 3 seconds via heartbeat!

---

## ⚙️ Technical Details

### **Registration Payload**

```json
{
  "name": "string (required)",
  "agent_type": "string (required, e.g., 'worker')",
  "version": "string (required, e.g., '1.0.0')",
  "framework": "string (required, e.g., 'langraph')",
  "capabilities": ["string (optional)"],
  "hostname": "string (optional, auto-detected)",
  "pid": "integer (optional, auto-detected)"
}
```

**Response:**
```json
{
  "id": "uuid",
  "status": "starting",
  "...": "other fields"
}
```

### **Heartbeat Payload**

```json
{
  "status": "healthy|busy|starting|offline",
  "cpu_percent": 25.5,
  "memory_percent": 45.2,
  "active_tasks": 3
}
```

---

## 🎨 Detection Mechanism

### **How agents are identified:**

```
Each agent is uniquely identified by:
  - UUID (server-generated, guaranteed unique)
  - hostname (machine name)
  - pid (process ID)
  - name (user-provided)
```

### **Multi-Setup Scenario:**
```
Setup A: LangGraph agent → "demo-1", PID 5432, UUID abc123
Setup B: CrewAI agent   → "demo-1", PID 5564, UUID def456
Result: Both detected (different UUIDs, different PIDs)
```

✅ Detection works across frameworks
✅ Detection works across different setups
✅ Detection works on same machine
✅ Each agent gets unique UUID

---

## 📋 Integration Checklist

Quick checklist for integration:

- [ ] Choose integration path (SDK or HTTP)
- [ ] Prepare agent metadata (name, framework, version)
- [ ] Call registration endpoint
- [ ] Save returned agent ID
- [ ] Send heartbeat every 3 seconds
- [ ] Update active_tasks while working
- [ ] Call unregister on shutdown
- [ ] Test on dashboard
- [ ] Handle failures gracefully

See **INTEGRATION_CHECKLIST.md** for detailed steps.

---

## 🐛 Common Issues

| Problem | Solution |
|---------|----------|
| Agent not on dashboard | Check registration succeeded, verify control tower running |
| "Agent offline" | Heartbeat failing - check network, restart agent |
| Same-name collision | Use unique names like "framework-purpose-env" |
| Integration confusion | Start with QUICK_START.md + FRAMEWORK_EXAMPLES.py |
| Multiple frameworks | They all work the same way - just use HTTP API |

---

## 🔐 Security Notes

### **Current Implementation:**
- ✅ No authentication (suitable for localhost)
- ✅ CORS restricted to localhost
- ✅ Basic validation on inputs

### **For Production:**
- ⚠️ Add API key authentication
- ⚠️ Use HTTPS
- ⚠️ Implement rate limiting
- ⚠️ Add agent verification
- ⚠️ Restrict to known hosts

---

## ⚡ Performance

Integration has minimal impact:

- **Registration**: ~10-50ms (one time)
- **Heartbeat**: ~10-50ms (every 3 seconds)
- **Memory**: ~2-5MB (SDK background thread)
- **CPU**: <1% (heartbeat thread)
- **Bandwidth**: ~280 bytes/second

✅ Negligible - won't slow down your agent

---

## 🎓 Learning Path

1. **5 min**: Read QUICK_START.md
2. **5 min**: Look at FRAMEWORK_EXAMPLES.py for your framework
3. **15-30 min**: Follow INTEGRATION_CHECKLIST.md
4. **5 min**: Verify on dashboard
5. **Optional**: Read INTEGRATION_GUIDE.md for advanced topics

**Total: 30-45 minutes to full integration**

---

## 📖 File Reference

| File | Purpose | Read Time |
|------|---------|-----------|
| QUICK_START.md | Get started fast | 5 min |
| INTEGRATION_CHECKLIST.md | Step-by-step guide | 20 min |
| FRAMEWORK_EXAMPLES.py | Code examples | 10 min |
| THIRD_PARTY_INTEGRATION_SUMMARY.md | Architecture overview | 10 min |
| INTEGRATION_GUIDE.md | Complete reference | 15 min |
| INTEGRATION_ARCHITECTURE.md | Deep dive | 20 min |
| INTEGRATION_README.md (this file) | Overview | 5 min |

---

## 🎯 Next Steps

### **To integrate an agent:**
1. Open **QUICK_START.md**
2. Follow steps for your framework
3. Open **FRAMEWORK_EXAMPLES.py** and copy relevant example
4. Run **INTEGRATION_CHECKLIST.md** verification steps
5. Check dashboard at `http://localhost:5173`

### **For detailed reference:**
1. See **INTEGRATION_GUIDE.md** for complete API
2. See **INTEGRATION_ARCHITECTURE.md** for technical details
3. See **FRAMEWORK_EXAMPLES.py** for more patterns

---

## 💡 Key Takeaways

✅ **Any framework works** - LangGraph, CrewAI, PydanticAI, custom, Node.js, Go, etc.

✅ **Minimal code** - 3 lines with SDK, 20-50 with HTTP API

✅ **Auto-detected** - Each agent gets unique UUID on registration

✅ **Real-time** - Dashboard updates every 3 seconds via heartbeat

✅ **No performance impact** - <1% CPU, ~280 bytes/second bandwidth

✅ **Easy to debug** - See live status and metrics on dashboard

✅ **Graceful fallback** - Agent works even if monitoring fails

---

## ❓ FAQ

**Q: Do I need to use the provided SDK?**
A: No, you can use the HTTP API directly. SDK is just a convenience.

**Q: Will agents from different frameworks conflict?**
A: No, each gets a unique UUID. Use unique names to avoid confusion.

**Q: What if registration fails?**
A: Agent continues without monitoring. Log and continue.

**Q: What if heartbeat fails?**
A: Agent continues, Control Tower marks it offline after 15 seconds.

**Q: Can I use non-Python languages?**
A: Yes, use the HTTP API with any language's HTTP library.

**Q: How is an agent identified as unique?**
A: UUID (server-generated) + hostname + PID + name

**Q: Can I run multiple agents from same framework?**
A: Yes, use unique names. Each gets different UUID and PID.

**Q: Is there any performance impact?**
A: Negligible - <1% CPU, 280 bytes/second bandwidth.

---

## 🚀 Getting Started

Ready to integrate? Start here:

1. **QUICK_START.md** ← Read first
2. **FRAMEWORK_EXAMPLES.py** ← Copy code
3. **INTEGRATION_CHECKLIST.md** ← Follow steps
4. **Dashboard** ← See your agent!

Good luck! 🎉

---

**Last updated:** 2026-01-15
**Version:** 1.0
**Status:** Complete guide for third-party integration
