"""
Integration examples for popular Python agent frameworks
"""

# ============================================================================
# LANGRAPH INTEGRATION
# ============================================================================

from langgraph.graph import StateGraph
from typing import TypedDict
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[0] / "agent_sdk"))
from agent_sdk import ControlTowerAgent


class ResearchState(TypedDict):
    query: str
    research_results: str


def langraph_example():
    """Example: Integrate LangGraph agent with Control Tower"""
    
    # Create your LangGraph workflow
    workflow = StateGraph(ResearchState)
    
    # Add nodes
    def research_node(state: ResearchState):
        # Your research logic here
        return {"research_results": f"Results for: {state['query']}"}
    
    workflow.add_node("research", research_node)
    workflow.add_edge("__start__", "research")
    workflow.add_edge("research", "__end__")
    
    app = workflow.compile()
    
    # Wrap with Control Tower monitoring
    tower = ControlTowerAgent(
        name="langraph-research-agent",
        agent_type="researcher",
        version="1.0.0",
        framework="langraph",
        capabilities=["research", "analysis", "summarization"],
        control_tower_url="http://localhost:8000"
    )
    
    # Start monitoring
    tower.start()
    
    try:
        # Use your agent
        queries = [
            "What is RAG?",
            "What is LangGraph?",
            "What is an agent?",
        ]
        
        for query in queries:
            tower.active_tasks = 1
            result = app.invoke({"query": query})
            tower.active_tasks = 0
            print(f"Query: {query}")
            print(f"Result: {result['research_results']}\n")
    
    finally:
        # Always cleanup
        tower.stop()


# ============================================================================
# CREWAI INTEGRATION
# ============================================================================

from crewai import Agent, Task, Crew
import requests
import threading
import os
import psutil
import time


class CrewAIMonitor:
    """Lightweight monitor for CrewAI agents"""
    
    def __init__(self, control_tower_url="http://localhost:8000"):
        self.control_tower_url = control_tower_url.rstrip("/")
        self.agent_id = None
        self.active_tasks = 0
        self._running = False
        self._heartbeat_thread = None
    
    def register(self, name: str, agent_type: str, version: str, capabilities: list[str]):
        """Register the crew with control tower"""
        payload = {
            "name": name,
            "agent_type": agent_type,
            "version": version,
            "framework": "crewai",
            "capabilities": capabilities,
            "pid": os.getpid(),
        }
        
        try:
            response = requests.post(
                f"{self.control_tower_url}/register",
                json=payload,
                timeout=5
            )
            response.raise_for_status()
            self.agent_id = response.json()["id"]
            self._running = True
            self._start_heartbeat()
            print(f"✓ Registered with Control Tower (ID: {self.agent_id})")
            return self.agent_id
        except requests.RequestException as e:
            print(f"✗ Failed to register with Control Tower: {e}")
            return None
    
    def _start_heartbeat(self):
        """Start background heartbeat thread"""
        def heartbeat_loop():
            process = psutil.Process(os.getpid())
            while self._running:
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
                except requests.RequestException:
                    pass  # Silently fail (can add logging here)
                
                time.sleep(3)
        
        self._heartbeat_thread = threading.Thread(target=heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()
    
    def stop(self):
        """Unregister from control tower"""
        self._running = False
        if self._heartbeat_thread:
            self._heartbeat_thread.join(timeout=2)
        
        if self.agent_id:
            try:
                requests.post(
                    f"{self.control_tower_url}/unregister/{self.agent_id}",
                    timeout=5
                )
                print(f"✓ Unregistered from Control Tower")
            except requests.RequestException as e:
                print(f"✗ Failed to unregister: {e}")


def crewai_example():
    """Example: Integrate CrewAI with Control Tower"""
    
    # Create monitor
    monitor = CrewAIMonitor()
    
    # Register crew
    monitor.register(
        name="crewai-research-team",
        agent_type="crew",
        version="1.0.0",
        capabilities=["research", "analysis", "writing"]
    )
    
    try:
        # Define agents
        researcher = Agent(
            role="Senior Research Analyst",
            goal="Uncover research insights",
            backstory="Expert researcher with 10 years experience"
        )
        
        writer = Agent(
            role="Content Writer",
            goal="Write engaging content",
            backstory="Professional content writer"
        )
        
        # Define tasks
        research_task = Task(
            description="Research the topic: What is AI?",
            agent=researcher,
            expected_output="Detailed research findings"
        )
        
        write_task = Task(
            description="Write an article based on research",
            agent=writer,
            expected_output="Well-written article"
        )
        
        # Create crew
        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, write_task]
        )
        
        # Track work
        monitor.active_tasks = len(crew.tasks)
        result = crew.kickoff()
        monitor.active_tasks = 0
        
        print("Crew output:")
        print(result)
    
    finally:
        monitor.stop()


# ============================================================================
# PYDANTIC AI INTEGRATION
# ============================================================================

from pydantic_ai import Agent as PydanticAIAgent


class MonitoredPydanticAI:
    """Context manager for monitoring PydanticAI agents"""
    
    def __init__(self, agent: PydanticAIAgent, name: str, **tower_kwargs):
        self.agent = agent
        self.tower = ControlTowerAgent(name=name, **tower_kwargs)
    
    def __enter__(self):
        self.tower.start()
        return self
    
    def __exit__(self, *args):
        self.tower.stop()
    
    async def run(self, *args, **kwargs):
        """Run agent with monitoring"""
        self.tower.active_tasks = 1
        try:
            result = await self.agent.run(*args, **kwargs)
            return result
        finally:
            self.tower.active_tasks = 0


async def pydantic_ai_example():
    """Example: Integrate PydanticAI with Control Tower"""
    
    # Create your PydanticAI agent
    pydantic_agent = PydanticAIAgent(
        model="openai:gpt-4",
        system_prompt="You are a helpful assistant."
    )
    
    # Wrap with monitoring
    with MonitoredPydanticAI(
        pydantic_agent,
        name="pydantic-qa-agent",
        agent_type="qa",
        version="1.0.0",
        framework="pydantic_ai",
        capabilities=["qa", "reasoning", "summarization"]
    ) as monitored:
        # Use agent normally
        response = await monitored.run("What is machine learning?")
        print(f"Response: {response.data}")


# ============================================================================
# AUTOGEN INTEGRATION
# ============================================================================

from autogen import AssistantAgent, UserProxyAgent


class AutoGenMonitor:
    """Monitor for AutoGen multi-agent systems"""
    
    def __init__(self, control_tower_url="http://localhost:8000"):
        self.control_tower_url = control_tower_url.rstrip("/")
        self.agent_id = None
        self.active_tasks = 0
        self._running = False
        self._heartbeat_thread = None
    
    def register(self, name: str, version: str, capabilities: list[str]):
        """Register the AutoGen system"""
        payload = {
            "name": name,
            "agent_type": "multi_agent_system",
            "version": version,
            "framework": "autogen",
            "capabilities": capabilities,
            "pid": os.getpid(),
        }
        
        try:
            response = requests.post(
                f"{self.control_tower_url}/register",
                json=payload,
                timeout=5
            )
            response.raise_for_status()
            self.agent_id = response.json()["id"]
            self._running = True
            self._start_heartbeat()
            return self.agent_id
        except requests.RequestException as e:
            print(f"Failed to register: {e}")
            return None
    
    def _start_heartbeat(self):
        """Start heartbeat"""
        def heartbeat_loop():
            process = psutil.Process(os.getpid())
            while self._running:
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
                except:
                    pass
                time.sleep(3)
        
        self._heartbeat_thread = threading.Thread(target=heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()
    
    def stop(self):
        """Stop monitoring"""
        self._running = False
        if self._heartbeat_thread:
            self._heartbeat_thread.join(timeout=2)
        if self.agent_id:
            try:
                requests.post(
                    f"{self.control_tower_url}/unregister/{self.agent_id}",
                    timeout=5
                )
            except:
                pass


def autogen_example():
    """Example: Integrate AutoGen with Control Tower"""
    
    monitor = AutoGenMonitor()
    monitor.register(
        name="autogen-chat-system",
        version="1.0.0",
        capabilities=["code_generation", "debugging", "conversation"]
    )
    
    try:
        # Create AutoGen agents
        config_list = [
            {
                "model": "gpt-4",
                "api_key": "your-api-key",
            }
        ]
        
        assistant = AssistantAgent(
            name="assistant",
            llm_config={"config_list": config_list}
        )
        
        user_proxy = UserProxyAgent(
            name="user",
            human_input_mode="NEVER"
        )
        
        # Track conversation
        monitor.active_tasks = 1
        user_proxy.initiate_chat(
            assistant,
            message="Write a Python function to calculate fibonacci"
        )
        monitor.active_tasks = 0
    
    finally:
        monitor.stop()


# ============================================================================
# CUSTOM AGENT INTEGRATION
# ============================================================================

class CustomAgent:
    """Example custom agent framework"""
    
    def __init__(self, name: str, rules: list[str]):
        self.name = name
        self.rules = rules
        self.state = "idle"
    
    def execute_task(self, task: str) -> str:
        """Execute a task"""
        self.state = "running"
        # Your custom logic here
        result = f"Processed: {task}"
        self.state = "idle"
        return result


def custom_agent_example():
    """Example: Integrate custom agent with Control Tower"""
    
    # Create your custom agent
    agent = CustomAgent(
        name="my-custom-agent",
        rules=["rule1", "rule2"]
    )
    
    # Wrap with SDK
    tower = ControlTowerAgent(
        name="custom-agent-monitored",
        agent_type="custom",
        version="1.0.0",
        framework="custom",
        capabilities=["task_execution", "reasoning"]
    )
    
    tower.start()
    
    try:
        tasks = ["task1", "task2", "task3"]
        tower.active_tasks = len(tasks)
        
        for task in tasks:
            result = agent.execute_task(task)
            print(f"Task result: {result}")
            tower.active_tasks -= 1
    
    finally:
        tower.stop()


# ============================================================================
# GENERIC HTTP-BASED INTEGRATION
# ============================================================================

def generic_http_integration_example():
    """
    For any framework - minimal HTTP integration
    This works with any language/framework
    """
    
    import requests
    import json
    
    # Step 1: Register
    register_payload = {
        "name": "generic-agent",
        "agent_type": "worker",
        "version": "1.0.0",
        "framework": "custom",
        "capabilities": ["task_execution"],
    }
    
    response = requests.post(
        "http://localhost:8000/register",
        json=register_payload,
        timeout=5
    )
    agent_id = response.json()["id"]
    print(f"Registered agent: {agent_id}")
    
    # Step 2: Send heartbeats periodically
    def send_heartbeat():
        heartbeat_payload = {
            "status": "busy",
            "cpu_percent": 25.5,
            "memory_percent": 45.2,
            "active_tasks": 3,
        }
        
        requests.post(
            f"http://localhost:8000/heartbeat/{agent_id}",
            json=heartbeat_payload,
            timeout=5
        )
    
    # Send heartbeat every 3 seconds
    for _ in range(10):
        send_heartbeat()
        time.sleep(3)
    
    # Step 3: Unregister
    requests.post(
        f"http://localhost:8000/unregister/{agent_id}",
        timeout=5
    )
    print(f"Unregistered agent: {agent_id}")


if __name__ == "__main__":
    print("Framework Integration Examples")
    print("=" * 50)
    print("\n1. LangGraph example")
    print("2. CrewAI example")
    print("3. PydanticAI example (async)")
    print("4. AutoGen example")
    print("5. Custom agent example")
    print("6. Generic HTTP integration")
    print("\nRun each example individually based on installed frameworks")
