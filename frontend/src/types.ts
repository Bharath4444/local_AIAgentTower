export type AgentStatus = "starting" | "healthy" | "busy" | "offline";

export type Agent = {
  id: string;
  name: string;
  agent_type: string;
  version: string;
  framework: string;
  hostname: string;
  pid: number;
  capabilities: string[];
  status: AgentStatus;
  cpu_percent: number | null;
  memory_percent: number | null;
  active_tasks: number;
  started_at: string;
  last_heartbeat_at: string | null;
};
