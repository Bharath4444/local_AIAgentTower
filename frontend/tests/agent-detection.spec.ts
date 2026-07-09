import { spawn, type ChildProcess } from "child_process";
import path from "path";

import { expect, test } from "@playwright/test";

type Agent = {
  id: string;
  name: string;
  status: string;
};

const repoRoot = path.resolve(__dirname, "..", "..");
const pythonExe = path.join(repoRoot, ".venv", "Scripts", "python.exe");
const demoAgentScript = path.join(repoRoot, "demo_agent", "demo_agent.py");
const apiBaseUrl = process.env.CONTROL_TOWER_API_URL ?? "http://127.0.0.1:8000";
const appUrl = process.env.CONTROL_TOWER_APP_URL ?? "http://127.0.0.1:5173";

test("spawned demo agents are detected by API and dashboard", async ({ page, request }) => {
  const runId = `codex-e2e-${Date.now()}`;
  const names = Array.from({ length: 3 }, (_, index) => `${runId}-${index + 1}`);
  const processes: ChildProcess[] = [];

  async function agents(): Promise<Agent[]> {
    const response = await request.get(`${apiBaseUrl}/agents`);
    expect(response.ok()).toBeTruthy();
    return (await response.json()) as Agent[];
  }

  try {
    const health = await request.get(`${apiBaseUrl}/health`);
    expect(health.ok()).toBeTruthy();

    for (const name of names) {
      processes.push(
        spawn(
          pythonExe,
          [demoAgentScript, "--name", name, "--control-tower-url", apiBaseUrl],
          {
            cwd: repoRoot,
            stdio: "ignore",
            windowsHide: true,
          },
        ),
      );
    }

    await expect
      .poll(
        async () => {
          const detected = (await agents()).filter(
            (agent) => names.includes(agent.name) && agent.status !== "offline",
          );
          return detected.length;
        },
        { timeout: 30_000, intervals: [1_000, 2_000, 3_000] },
      )
      .toBe(3);

    await page.goto(appUrl, { waitUntil: "domcontentloaded" });
    await expect(page.getByRole("heading", { name: "AI Agent Control Tower" })).toBeVisible();
    await expect(page.getByText("Polling", { exact: true })).toBeVisible();

    const liveAgents = page.getByLabel("Live agents");
    for (const name of names) {
      await expect(liveAgents.getByText(name, { exact: true })).toBeVisible({ timeout: 10_000 });
    }

    await liveAgents.getByText(names[1], { exact: true }).click();
    await expect(page.locator(".detail-panel")).toContainText(names[1]);
    await expect(page.locator(".detail-panel")).toContainText("worker");
    await expect(page.locator(".detail-panel")).toContainText("demo");

    const viewportFit = await page.evaluate(() => {
      const main = document.querySelector("main")?.getBoundingClientRect();
      return {
        canScrollX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
        mainFitsWidth: main ? main.left >= 0 && main.right <= window.innerWidth : false,
        mainStartsInViewport: main ? main.top >= 0 && main.top < window.innerHeight : false,
      };
    });

    expect(viewportFit).toEqual({
      canScrollX: false,
      mainFitsWidth: true,
      mainStartsInViewport: true,
    });
  } finally {
    for (const process of processes) {
      if (!process.killed) {
        process.kill();
      }
    }

    const registered = await agents().catch(() => []);
    await Promise.all(
      registered
        .filter((agent) => names.includes(agent.name))
        .map((agent) => request.post(`${apiBaseUrl}/unregister/${agent.id}`).catch(() => undefined)),
    );
  }
});
