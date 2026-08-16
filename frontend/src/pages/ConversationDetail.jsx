import { Link, useParams } from "react-router-dom";
import useSWR from "swr";
import { api } from "../lib/api";
import TraitTrajectoryChart from "../components/TraitTrajectoryChart";
import Transcript from "../components/Transcript";

export default function ConversationDetail() {
  const { id } = useParams();

  const { data: convo } = useSWR(
    id ? ["conversation", id] : null,
    () => api.getConversation(id),
    { refreshInterval: (data) => (data?.status === "running" ? 1000 : 0) }
  );

  if (!convo) return <main style={{ padding: "2rem" }}>Loading…</main>;

  return (
    <main style={{ maxWidth: 860, margin: "0 auto", padding: "2rem 1rem", fontFamily: "system-ui" }}>
      <Link to="/">← back</Link>
      <h1>{convo.task_description}</h1>
      <p style={{ color: "#888" }}>
        status: <strong>{convo.status}</strong> · final quality: {convo.final_quality?.toFixed(2) ?? "—"}
      </p>

      <h2>Trait trajectory</h2>
      <TraitTrajectoryChart turns={convo.turns} />

      <h2 style={{ marginTop: "2rem" }}>Transcript</h2>
      <Transcript turns={convo.turns} />
    </main>
  );
}
