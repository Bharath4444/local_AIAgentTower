import atexit
import os
import socket
import threading
import time
from typing import Any

import psutil
import requests


class ControlTowerAgent:
    def __init__(
        self,
        name: str,
        agent_type: str,
        version: str,
        framework: str,
        capabilities: list[str],
        control_tower_url: str = "http://localhost:8000",
    ) -> None:
        self.name = name
        self.agent_type = agent_type
        self.version = version
        self.framework = framework
        self.capabilities = capabilities
        self.control_tower_url = control_tower_url.rstrip("/")
        self.agent_id: str | None = None
        self.active_tasks = 0
        self._stop_event = threading.Event()
        self._heartbeat_thread: threading.Thread | None = None
        self._process = psutil.Process(os.getpid())

    def start(self) -> None:
        response = requests.post(
            f"{self.control_tower_url}/register",
            json={
                "name": self.name,
                "agent_type": self.agent_type,
                "version": self.version,
                "framework": self.framework,
                "capabilities": self.capabilities,
                "hostname": socket.gethostname(),
                "pid": os.getpid(),
            },
            timeout=5,
        )
        response.raise_for_status()
        self.agent_id = response.json()["id"]
        self._process.cpu_percent(interval=None)
        self._heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()
        atexit.register(self.stop)

    def stop(self) -> None:
        if self._stop_event.is_set():
            return
        self._stop_event.set()
        if self._heartbeat_thread and self._heartbeat_thread.is_alive():
            self._heartbeat_thread.join(timeout=2)
        if self.agent_id:
            try:
                requests.post(
                    f"{self.control_tower_url}/unregister/{self.agent_id}",
                    timeout=5,
                )
            except requests.RequestException:
                pass
            self.agent_id = None

    def _heartbeat_loop(self) -> None:
        while not self._stop_event.is_set():
            self._send_heartbeat()
            self._stop_event.wait(3)

    def _send_heartbeat(self) -> None:
        if not self.agent_id:
            return
        payload: dict[str, Any] = {
            "status": "busy" if self.active_tasks > 0 else "healthy",
            "cpu_percent": self._process.cpu_percent(interval=None),
            "memory_percent": self._process.memory_percent(),
            "active_tasks": self.active_tasks,
        }
        try:
            requests.post(
                f"{self.control_tower_url}/heartbeat/{self.agent_id}",
                json=payload,
                timeout=5,
            ).raise_for_status()
        except requests.RequestException:
            pass
