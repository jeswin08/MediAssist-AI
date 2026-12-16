import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import { Card, Skeleton, Alert, EmptyState } from "../components/ui";
import { useStats } from "../features/admin/hooks";
export default function Dashboard() {
  const { data: d, error } = useStats();
  if (error) return <Alert type="error">{error.message}</Alert>;
  if (!d) return <Skeleton />;
  return (
    <>
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {Object.entries({
          "Total users": d.total_users,
          "Questions today": d.questions_today,
          "Average latency": d.avg_response_ms + " ms",
          "Insufficient sources": Math.round(d.insufficient_rate * 100) + "%",
        }).map(([k, v]) => (
          <Card key={k}>
            {k}
            <p className="text-3xl font-bold text-teal-800">{v}</p>
          </Card>
        ))}
      </div>
      {(["day", "topic"] as const).map((k) => {
        const data = k === "day" ? d.questions_per_day : d.top_topics;
        return (
          <Card key={k}>
            <h2>{k === "day" ? "Questions per day" : "Top topics"}</h2>
            {data.length ? (
              <ResponsiveContainer width="100%" height={230}>
                <BarChart
                  data={data.map((r) => ({
                    label: "day" in r ? r.day : r.topic,
                    count: r.count,
                  }))}
                >
                  <XAxis dataKey="label" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#0f766e" radius={6} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <EmptyState>No data available.</EmptyState>
            )}
          </Card>
        );
      })}
    </>
  );
}
