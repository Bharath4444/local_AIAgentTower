import type { Agent } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function fetchAgents(): Promise<Agent[]> {
  return getJson<Agent[]>("/agents");
}

export function fetchAgent(agentId: string): Promise<Agent> {
  return getJson<Agent>(`/agents/${agentId}`);
}
