import { useEffect, useMemo, useState } from "react";

import { fetchAgents } from "./api";
import { AgentDetail } from "./components/AgentDetail";
import { AgentTable } from "./components/AgentTable";
import { SummaryCards } from "./components/SummaryCards";
import type { Agent } from "./types";

export default function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdatedAt, setLastUpdatedAt] = useState<Date | null>(null);

  useEffect(() => {
    let isMounted = true;

    async function loadAgents() {
      try {
        const nextAgents = await fetchAgents();
        if (!isMounted) {
          return;
        }
        setAgents(nextAgents);
        setError(null);
        setLastUpdatedAt(new Date());
        setSelectedAgentId((current) => {
          if (current && nextAgents.some((agent) => agent.id === current)) {
            return current;
          }
          return nextAgents[0]?.id ?? null;
        });
      } catch (requestError) {
        if (isMounted) {
          setError(requestError instanceof Error ? requestError.message : "Failed to load agents");
        }
      }
    }

    loadAgents();
    const interval = window.setInterval(loadAgents, 2500);

    return () => {
      isMounted = false;
      window.clearInterval(interval);
    };
  }, []);

  const selectedAgent = useMemo(
    () => agents.find((agent) => agent.id === selectedAgentId) ?? null,
    [agents, selectedAgentId],
  );

  return (
    <>
      <style>{styles}</style>
      <main>
        <header className="topbar">
          <div>
            <h1>AI Agent Control Tower</h1>
            <p>Live local processes reporting through the SDK heartbeat.</p>
          </div>
          <div className="refresh-meta">
            <span>{error ? "API offline" : "Polling"}</span>
            <strong>{lastUpdatedAt ? lastUpdatedAt.toLocaleTimeString() : "--:--"}</strong>
          </div>
        </header>

        {error && <div className="error-banner">{error}</div>}

        <SummaryCards agents={agents} />

        <div className="workspace">
          <AgentTable
            agents={agents}
            selectedAgentId={selectedAgentId}
            onSelectAgent={setSelectedAgentId}
          />
          <AgentDetail agent={selectedAgent} />
        </div>
      </main>
    </>
  );
}

const styles = `
:root {
  color: #172026;
  background: #eef2f3;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  letter-spacing: 0;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  min-width: 320px;
  min-height: 100vh;
}

main {
  width: min(1280px, calc(100vw - 32px));
  margin: 0 auto;
  padding: 28px 0;
}

.topbar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 20px;
}

h1, h2, p {
  margin: 0;
}

h1 {
  font-size: clamp(28px, 4vw, 42px);
  font-weight: 760;
}

.topbar p,
.muted {
  color: #66737a;
  margin-top: 6px;
}

.refresh-meta {
  min-width: 132px;
  border: 1px solid #cad4d8;
  border-radius: 8px;
  padding: 10px 12px;
  background: #ffffff;
  text-align: right;
}

.refresh-meta span {
  display: block;
  color: #66737a;
  font-size: 12px;
  text-transform: uppercase;
}

.refresh-meta strong {
  font-size: 16px;
}

.error-banner {
  border: 1px solid #f0b7b1;
  background: #fff0ee;
  color: #9c2f24;
  padding: 12px 14px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.summary-card {
  background: #ffffff;
  border: 1px solid #cad4d8;
  border-radius: 8px;
  padding: 16px;
}

.summary-card span {
  color: #66737a;
  font-size: 13px;
}

.summary-card strong {
  display: block;
  font-size: 30px;
  line-height: 1.1;
  margin-top: 8px;
}

.workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 16px;
  align-items: start;
}

.table-shell,
.detail-panel {
  background: #ffffff;
  border: 1px solid #cad4d8;
  border-radius: 8px;
  overflow: hidden;
}

table {
  border-collapse: collapse;
  width: 100%;
}

th,
td {
  padding: 13px 14px;
  text-align: left;
  border-bottom: 1px solid #e2e8ea;
  font-size: 14px;
  white-space: nowrap;
}

th {
  color: #66737a;
  font-size: 12px;
  text-transform: uppercase;
  background: #f8fafb;
}

tbody tr {
  cursor: pointer;
}

tbody tr:hover,
.selected-row {
  background: #edf7f6;
}

td strong,
td span {
  display: block;
}

td span {
  color: #66737a;
  font-size: 12px;
  margin-top: 2px;
}

.empty-state {
  color: #66737a;
  text-align: center;
  padding: 36px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
  border-radius: 999px;
  padding: 3px 9px;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.status-starting {
  color: #7a4f00;
  background: #fff3cc;
}

.status-healthy {
  color: #0f6c45;
  background: #dff5e7;
}

.status-busy {
  color: #195b8c;
  background: #dbeefe;
}

.status-offline {
  color: #8d2c24;
  background: #ffe3df;
}

.detail-panel {
  padding: 18px;
}

.detail-panel header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.detail-panel h2 {
  font-size: 20px;
}

dl {
  display: grid;
  grid-template-columns: 112px minmax(0, 1fr);
  gap: 10px 12px;
  margin: 0;
}

dt {
  color: #66737a;
  font-size: 13px;
}

dd {
  margin: 0;
  min-width: 0;
  overflow-wrap: anywhere;
  font-size: 13px;
}

@media (max-width: 900px) {
  main {
    width: min(100vw - 20px, 720px);
    padding: 18px 0;
  }

  .topbar {
    align-items: stretch;
    flex-direction: column;
  }

  .refresh-meta {
    text-align: left;
  }

  .summary-grid,
  .workspace {
    grid-template-columns: 1fr;
  }

  .table-shell {
    overflow-x: auto;
  }

  table {
    min-width: 720px;
  }
}
`;
