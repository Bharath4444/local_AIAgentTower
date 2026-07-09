import type { Agent, AgentStatus } from "../types";

type Props = {
  agents: Agent[];
  selectedAgentId: string | null;
  onSelectAgent: (agentId: string) => void;
};

function formatPercent(value: number | null): string {
  return value === null ? "-" : `${value.toFixed(1)}%`;
}

function relativeTime(value: string | null): string {
  if (!value) {
    return "-";
  }
  const seconds = Math.max(0, Math.round((Date.now() - new Date(value).getTime()) / 1000));
  if (seconds < 60) {
    return `${seconds}s ago`;
  }
  const minutes = Math.round(seconds / 60);
  return `${minutes}m ago`;
}

function statusLabel(status: AgentStatus) {
  return <span className={`status-badge status-${status}`}>{status}</span>;
}

export function AgentTable({ agents, selectedAgentId, onSelectAgent }: Props) {
  return (
    <section className="table-shell" aria-label="Live agents">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Status</th>
            <th>Last heartbeat</th>
            <th>CPU</th>
            <th>Memory</th>
            <th>PID</th>
          </tr>
        </thead>
        <tbody>
          {agents.map((agent) => (
            <tr
              key={agent.id}
              className={agent.id === selectedAgentId ? "selected-row" : ""}
              onClick={() => onSelectAgent(agent.id)}
            >
              <td>
                <strong>{agent.name}</strong>
                <span>{agent.agent_type}</span>
              </td>
              <td>{statusLabel(agent.status)}</td>
              <td>{relativeTime(agent.last_heartbeat_at)}</td>
              <td>{formatPercent(agent.cpu_percent)}</td>
              <td>{formatPercent(agent.memory_percent)}</td>
              <td>{agent.pid}</td>
            </tr>
          ))}
          {agents.length === 0 && (
            <tr>
              <td className="empty-state" colSpan={6}>
                No running agents registered yet.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </section>
  );
}
