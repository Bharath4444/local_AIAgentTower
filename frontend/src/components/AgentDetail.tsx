import type { Agent } from "../types";

type Props = {
  agent: Agent | null;
};

function formatDate(value: string | null): string {
  if (!value) {
    return "-";
  }
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "medium",
  }).format(new Date(value));
}

function formatMetric(value: number | null): string {
  return value === null ? "-" : `${value.toFixed(2)}%`;
}

export function AgentDetail({ agent }: Props) {
  if (!agent) {
    return (
      <aside className="detail-panel">
        <h2>Agent detail</h2>
        <p className="muted">Select an agent row.</p>
      </aside>
    );
  }

  return (
    <aside className="detail-panel">
      <header>
        <h2>{agent.name}</h2>
        <span className={`status-badge status-${agent.status}`}>{agent.status}</span>
      </header>
      <dl>
        <dt>ID</dt>
        <dd>{agent.id}</dd>
        <dt>Type</dt>
        <dd>{agent.agent_type}</dd>
        <dt>Framework</dt>
        <dd>{agent.framework}</dd>
        <dt>Version</dt>
        <dd>{agent.version}</dd>
        <dt>Host</dt>
        <dd>{agent.hostname}</dd>
        <dt>PID</dt>
        <dd>{agent.pid}</dd>
        <dt>CPU</dt>
        <dd>{formatMetric(agent.cpu_percent)}</dd>
        <dt>Memory</dt>
        <dd>{formatMetric(agent.memory_percent)}</dd>
        <dt>Active tasks</dt>
        <dd>{agent.active_tasks}</dd>
        <dt>Started</dt>
        <dd>{formatDate(agent.started_at)}</dd>
        <dt>Heartbeat</dt>
        <dd>{formatDate(agent.last_heartbeat_at)}</dd>
        <dt>Capabilities</dt>
        <dd>{agent.capabilities.length ? agent.capabilities.join(", ") : "-"}</dd>
      </dl>
    </aside>
  );
}
