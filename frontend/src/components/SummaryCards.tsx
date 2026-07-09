import type { Agent } from "../types";

type Props = {
  agents: Agent[];
};

export function SummaryCards({ agents }: Props) {
  const counts = agents.reduce(
    (acc, agent) => {
      acc.total += 1;
      acc[agent.status] += 1;
      return acc;
    },
    { total: 0, starting: 0, healthy: 0, busy: 0, offline: 0 },
  );

  return (
    <section className="summary-grid" aria-label="Agent summary">
      <article className="summary-card">
        <span>Total</span>
        <strong>{counts.total}</strong>
      </article>
      <article className="summary-card">
        <span>Healthy</span>
        <strong>{counts.healthy}</strong>
      </article>
      <article className="summary-card">
        <span>Busy</span>
        <strong>{counts.busy}</strong>
      </article>
      <article className="summary-card">
        <span>Offline</span>
        <strong>{counts.offline}</strong>
      </article>
    </section>
  );
}
