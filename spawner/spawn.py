import argparse
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Spawn demo Control Tower agents.")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--control-tower-url", default="http://localhost:8000")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    demo_agent = project_root / "demo_agent" / "demo_agent.py"
    processes: list[subprocess.Popen] = []

    for index in range(args.count):
        name = f"demo-{index + 1}"
        process = subprocess.Popen(
            [
                sys.executable,
                str(demo_agent),
                "--name",
                name,
                "--control-tower-url",
                args.control_tower_url,
            ],
            cwd=str(project_root),
        )
        processes.append(process)
        print(f"Spawned {name} with pid {process.pid}")

    print("Agents are running. Press Ctrl+C to stop them.")
    try:
        for process in processes:
            process.wait()
    except KeyboardInterrupt:
        print("Stopping agents...")
        for process in processes:
            process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    main()
