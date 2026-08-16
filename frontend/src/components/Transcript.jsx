export default function Transcript({ turns }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
      {(turns ?? []).map((t) => {
        const traitEntries = Object.entries(t.trait_alphas ?? {});
        const dominant =
          traitEntries.length > 0
            ? [...traitEntries].sort((a, b) => b[1] - a[1])[0]
            : undefined;
        const qualityValue =
          typeof t.reply_quality === "number" ? t.reply_quality : 0;

        return (
          <div
            key={t.turn_index}
            style={{
              border: "1px solid #e5e5e5",
              borderRadius: 8,
              padding: "0.75rem 1rem",
            }}
          >
            <div style={{ fontSize: 12, color: "#888", marginBottom: 4 }}>
              Turn {t.turn_index} — dominant trait:{" "}
              <strong>{dominant?.[0] ?? "—"}</strong>
              {dominant ? ` (${Number(dominant[1] ?? 0).toFixed(2)})` : ""}
            </div>
            <p style={{ margin: "0.25rem 0" }}>
              <strong>User:</strong> {t.user_message}
            </p>
            <p style={{ margin: "0.25rem 0" }}>
              <strong>Agent:</strong> {t.agent_reply}
            </p>
            <div
              style={{
                fontSize: 12,
                color: qualityValue >= 0.75 ? "#2e7d32" : "#b23b2e",
              }}
            >
              reply quality: {qualityValue.toFixed(2)}
            </div>
          </div>
        );
      })}
    </div>
  );
}
