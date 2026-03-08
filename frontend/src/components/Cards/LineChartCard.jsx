import { useState, useEffect } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Card } from "@mantine/core";

const MockData = [
  { month: "Jan", habitCheckins: 31, communityPosts: 41, moodCheckins: 55 },
  { month: "Feb", habitCheckins: 43, communityPosts: 37, moodCheckins: 60 },
  { month: "Mar", habitCheckins: 31, communityPosts: 41, moodCheckins: 55 },
  { month: "Apr", habitCheckins: 38, communityPosts: 34, moodCheckins: 60 },
  { month: "May", habitCheckins: 24, communityPosts: 10, moodCheckins: 60 },
  { month: "Jun", habitCheckins: 30, communityPosts: 14, moodCheckins: 55 },
  { month: "Jul", habitCheckins: 48, communityPosts: 28, moodCheckins: 60 },
  { month: "Aug", habitCheckins: 62, communityPosts: 50, moodCheckins: 70 },
  { month: "Sep", habitCheckins: 70, communityPosts: 54, moodCheckins: 62 },
  { month: "Oct", habitCheckins: 52, communityPosts: 45, moodCheckins: 55 },
  { month: "Nov", habitCheckins: 44, communityPosts: 38, moodCheckins: 62 },
  { month: "Dec", habitCheckins: 41, communityPosts: 18, moodCheckins: 64 },
];

const MockSegments = [
  { key: "habitCheckins",  label: "Habit Check-ins",  value: 44, dir: "up",   change: "+6%" },
  { key: "communityPosts", label: "Community Posts",  value: 32, dir: "down", change: "-5%" },
  { key: "moodCheckins",   label: "Mood Check-ins",   value: 61, dir: "flat", change: "+1%" },
];

const colors = {
  habitCheckins:  "#79E0C8",
  communityPosts: "#8A86E1",
  moodCheckins:   "#E65889",
};

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  const order = ["habitCheckins", "communityPosts", "moodCheckins"];
  const sorted = order.map(k => payload.find(p => p.dataKey === k)).filter(Boolean);
    return (
    <div className="custom-tooltip">
      <div className="tooltip-month">{label}</div>
      {sorted.map(entry => (
        <div key={entry.dataKey} className="tooltip-row">
          <div className="tooltip-dot" style={{ background: colors[entry.dataKey] }} />
          <span className="tooltip-name">
            {MockSegments.find(s => s.key === entry.dataKey)?.label ?? entry.dataKey}
          </span>
          <span className="tooltip-val" style={{ color: colors[entry.dataKey] }}>
            {entry.value}%
          </span>
        </div>
      ))}
    </div>
  );
};

export default function ParticipationTrends({
  title = "Participation Trends",
  subtitle = "Anonymised engagement activity",
  timeframe = "day",
  metric = "participation",
}) {
  const [chartData, setChartData] = useState([]);
  const [segments, setSegments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        const token = localStorage.getItem("authToken");
        if (!token) throw new Error("No authentication token found");

        const response = await fetch(
          `http://localhost:8000/api/aggregate-stats/?timeframe=${timeframe}&metric=${metric}`,
          {
            method: "GET",
            headers: {
              Authorization: `Token ${token}`,
              "Content-Type": "application/json",
            },
          }
        );

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.error || "Failed to fetch data");
        }

        const result = await response.json();
        setChartData(result.chartData || MockData);
        setSegments(result.segments || MockSegments);
      } catch (error) {
        console.error("Error fetching participation trends data:", error);
        setChartData(MockData);
        setSegments(MockSegments);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [timeframe, metric]);

  return (
    <Card withBorder padding="lg" radius="md" className="burnout-card" shadow="xs">
      <div className="card-header">
        <h2 className="card-title">{title}</h2>
        <p className="card-subtitle">{subtitle}</p>
      </div>

      {loading ? (
        <div className="keywords-card__loading">Loading...</div>
      ) : (
        <>
          {/* Legend + trend alert */}
          <div className="legend-row">
            {segments.map(seg => (
              <div key={seg.key} className="legend-item">
                <div className="legend-dot" style={{ background: colors[seg.key] }} />
                {seg.label}
              </div>
            ))}
            <span className="trend-label trend-label--warning">⚠ Engagement dipped May–Jun</span>
          </div>

          {/* Line chart */}
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={chartData}
                margin={{ top: 8, right: 4, bottom: 0, left: -18 }}
              >
                <CartesianGrid vertical={false} stroke="rgba(0,0,0,0.05)" strokeDasharray="4 4" />
                <XAxis
                  dataKey="month"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#6b7a90", fontSize: 12, fontFamily: "Inter, sans-serif" }}
                />
                <YAxis
                  tickFormatter={v => `${v}%`}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#6b7a90", fontSize: 11, fontFamily: "Inter, sans-serif" }}
                  ticks={[0, 20, 40, 60, 80, 100]}
                  domain={[0, 100]}
                />
                <Tooltip
                  content={<CustomTooltip />}
                  cursor={{ stroke: "rgba(0,0,0,0.08)", strokeWidth: 1 }}
                />
                <Line
                  type="monotone"
                  dataKey="habitCheckins"
                  stroke={colors.habitCheckins}
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 4 }}
                  connectNulls
                />
                <Line
                  type="monotone"
                  dataKey="communityPosts"
                  stroke={colors.communityPosts}
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 4 }}
                  connectNulls
                />
                <Line
                  type="monotone"
                  dataKey="moodCheckins"
                  stroke={colors.moodCheckins}
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 4 }}
                  connectNulls
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </Card>
  );
}