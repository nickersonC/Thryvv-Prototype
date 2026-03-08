import { useState, useEffect } from "react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Card } from "@mantine/core";
import "../../App.css";

const MockData = [
  { month: "Feb", low: 35, moderate: 38, high: 27 },
  { month: "Mar", low: 49, moderate: 27, high: 24 },
  { month: "Apr", low: 42, moderate: 33, high: 25 },
  { month: "May", low: 44, moderate: 31, high: 25 },
  { month: "Jun", low: 10, moderate: 55, high: 35 },
  { month: "Jul", low: 8,  moderate: 57, high: 35 },
  { month: "Aug", low: 9,  moderate: 56, high: 35 },
  { month: "Sep", low: 30, moderate: 42, high: 28 },
  { month: "Oct", low: 38, moderate: 37, high: 25 },
  { month: "Nov", low: 42, moderate: 33, high: 25 },
];

const MockSegments = [
  { key: "low",      label: "Low",      value: 52, dir: "down", change: "+4%"  },
  { key: "moderate", label: "Moderate", value: 33, dir: "flat", change: "–2%"  },
  { key: "high",     label: "High",     value: 15, dir: "up",   change: "+3%"  },
];

const colors = {
  low:      "#6DCDB3",
  moderate: "#F3A161",
  high:     "#E76E51",
};

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  const order = ["high", "moderate", "low"];
  const sorted = order.map(k => payload.find(p => p.dataKey === k)).filter(Boolean);
  return (
    <div className="custom-tooltip">
      <div className="tooltip-month">{label}</div>
      {sorted.map(entry => (
        <div key={entry.dataKey} className="tooltip-row">
          <div className="tooltip-dot" style={{ background: colors[entry.dataKey] }} />
          <span className="tooltip-name">
            {entry.dataKey.charAt(0).toUpperCase() + entry.dataKey.slice(1)}
          </span>
          <span className="tooltip-val" style={{ color: colors[entry.dataKey] }}>
            {entry.value}%
          </span>
        </div>
      ))}
    </div>
  );
};

export default function BurnoutRisk({
  title = "Burnout Risk",
  subtitle = "Overall risk based on survey and behavioral indicators",
  timeframe = "day",
  metric = "burnout",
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
        console.error("Error fetching burnout risk data:", error);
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
            <span className="trend-label trend-label--warning">⚠ High risk peaked Jun–Aug</span>
          </div>

          {/* Area chart */}
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 8, right: 4, bottom: 0, left: -18 }}>
                <defs>
                  {["low", "moderate", "high"].map(k => (
                    <linearGradient key={k} id={`grad-${k}`} x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%"   stopColor={colors[k]} stopOpacity={0.45} />
                      <stop offset="100%" stopColor={colors[k]} stopOpacity={0.08} />
                    </linearGradient>
                  ))}
                </defs>
                <CartesianGrid vertical={false} stroke="rgba(0,0,0,0.05)" />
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
                  ticks={[0, 25, 50, 75, 100]}
                  domain={[0, 100]}
                />
                <Tooltip
                  content={<CustomTooltip />}
                  cursor={{ stroke: "rgba(0,0,0,0.08)", strokeWidth: 1 }}
                />
                <Area type="monotone" dataKey="low"     stackId="1" stroke={colors.low}     strokeWidth={1.5} fill="url(#grad-low)"     />
                <Area type="monotone" dataKey="moderate" stackId="1" stroke={colors.moderate} strokeWidth={1.5} fill="url(#grad-moderate)" />
                <Area type="monotone" dataKey="high"      stackId="1" stroke={colors.high}      strokeWidth={1.5} fill="url(#grad-high)"      />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </Card>
  );
}