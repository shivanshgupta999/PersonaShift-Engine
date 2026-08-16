import { useState } from "react";
import { Link } from "react-router-dom";
import useSWR from "swr";
import { api } from "../lib/api";

export default function Home() {
  const { data: scenarios } = useSWR("scenarios", api.scenarios);
  const { data: conversations, mutate } = useSWR("conversations", api.listConversations, {
    refreshInterval: 3000, // poll while sims are running
  });
  const [starting, setStarting] = useState(false);

  async function handleStart(taskId) {
    setStarting(true);
    try {
      await api.startConversation(taskId);
      await mutate();
    } finally {
      setStarting(false);
    }
  }

  return (
    <main style={{ maxWidth: 860, margin: "0 auto", padding: "2rem 1rem", fontFamily: "system-ui" }}>
      <h1>Dynamic Persona Simulation</h1>
      <p style={{ color: "#555" }}>
        Fixed-intensity persona simulation (like Collinear&apos;s TraitBasis) assumes users hold a
        constant emotional level. This dashboard runs the same idea with a trait intensity that
        escalates on bad agent replies and de-escalates on good ones.
      </p>

      <h2>Start a new simulation</h2>
      <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        {scenarios &&
          Object.entries(scenarios).map(([id, description]) => (
            <button
              key={id}
              disabled={starting}
              onClick={() => handleStart(id)}
              style={{ padding: "0.5rem 0.75rem", borderRadius: 6, border: "1px solid #ccc", cursor: "pointer" }}
            >
              {id} — <span style={{ color: "#888" }}>{description}</span>
            </button>
          ))}
      </div>

      <h2 style={{ marginTop: "2rem" }}>Runs</h2>
      <table width="100%" cellPadding={8} style={{ borderCollapse: "collapse" }}>
        <thead>
          <tr style={{ textAlign: "left", borderBottom: "1px solid #ddd" }}>
            <th>Task</th>
            <th>Status</th>
            <th>Final quality</th>
            <th>Started</th>
          </tr>
        </thead>
        <tbody>
          {conversations?.map((c) => (
            <tr key={c.id} style={{ borderBottom: "1px solid #f0f0f0" }}>
              <td>{c.task_id}</td>
              <td>
                <StatusBadge status={c.status} />
              </td>
              <td>{c.final_quality?.toFixed(2) ?? "—"}</td>
              <td>{new Date(c.created_at).toLocaleTimeString()}</td>
              <td>
                <Link to={`/conversations/${c.id}`}>view →</Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}

function StatusBadge({ status }) {
  const color = status === "success" ? "#2e7d32" : status === "failed" ? "#b23b2e" : "#c78f0f";
  return <span style={{ color, fontWeight: 600 }}>{status}</span>;
}
