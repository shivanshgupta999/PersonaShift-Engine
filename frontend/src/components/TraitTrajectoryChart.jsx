import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const TRAIT_COLORS = {
  impatience: "#e6553a",
  skepticism: "#c78f0f",
  confusion: "#2f7ed8",
  incoherence: "#7e57c2",
};

/**
 * This chart is the whole pitch of the project in one image: unlike a fixed
 * TraitBasis-style intensity (which would render as flat horizontal lines),
 * these lines visibly rise after weak agent replies and fall after strong
 * ones -- you can literally see the user calm down or escalate turn by turn.
 */
export default function TraitTrajectoryChart({ turns }) {
  const safeTurns = turns ?? [];
  const data = safeTurns.map((t) => ({
    turn: `T${t.turn_index}`,
    quality: t.reply_quality ?? 0,
    ...(t.trait_alphas ?? {}),
  }));

  const traitKeys =
    safeTurns.length > 0 ? Object.keys(safeTurns[0].trait_alphas ?? {}) : [];

  return (
    <div style={{ width: "100%", height: 320 }}>
      <ResponsiveContainer>
        <LineChart
          data={data}
          margin={{ top: 10, right: 20, left: 0, bottom: 0 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="turn" />
          <YAxis domain={[0, 1]} />
          <Tooltip />
          <Legend />
          {traitKeys.map((key) => (
            <Line
              key={key}
              type="monotone"
              dataKey={key}
              stroke={TRAIT_COLORS[key] || "#888"}
              strokeWidth={2}
              dot={{ r: 3 }}
            />
          ))}
          <Line
            type="monotone"
            dataKey="quality"
            stroke="#2e7d32"
            strokeDasharray="4 4"
            strokeWidth={1.5}
            dot={false}
            name="reply quality"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
