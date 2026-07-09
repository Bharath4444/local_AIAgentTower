import argparse
import random
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "agent_sdk"))

from agent_sdk import ControlTowerAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a demo Control Tower agent.")
    parser.add_argument("--name", default=f"demo-{random.randint(1000, 9999)}")
    parser.add_argument("--control-tower-url", default="http://localhost:8000")
    args = parser.parse_args()

    agent = ControlTowerAgent(
        name=args.name,
        agent_type="worker",
        version="0.1",
        framework="custom",
        capabilities=["demo"],
        control_tower_url=args.control_tower_url,
    )
    agent.start()

    try:
        while True:
            agent.active_tasks = random.choice([0, 0, 1])
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        agent.stop()


if __name__ == "__main__":
    main()
