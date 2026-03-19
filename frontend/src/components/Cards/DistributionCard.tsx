import { useState } from "react";
import {
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  ReferenceLine,
} from "recharts";
import { Card } from "@mantine/core";
import "../../styles/index.css";

export type DistributionBin = {
  bin: string;
  count: number;
  rangeStart: number;
};

export type DistributionMetric = {
  key: string;
  label: string;
  unit: string;
  data: DistributionBin[];
  mean: number;
  median: number;
  goalThreshold?: number;
  goalLabel?: string;
  alertText?: string;
  color?: string;
};

type DistributionCardProps = {
  title?: string;
  subtitle?: string;
  metrics?: DistributionMetric[];
  loading?: boolean;
};

const METRICS: DistributionMetric[] = [
  {
    key: "steps",
    label: "Steps",
    unit: "steps",
    color: "#478776",
    mean: 6420,
    median: 6100,
    goalThreshold: 8000,
    goalLabel: "meet 8k goal",
    alertText: "↓ 12% below WHO recommended 8k",
    data: [
      { bin: "0–1k",    count: 8,  rangeStart: 0     },
      { bin: "1k–2k",   count: 14, rangeStart: 1000  },
      { bin: "2k–3k",   count: 22, rangeStart: 2000  },
      { bin: "3k–4k",   count: 38, rangeStart: 3000  },
      { bin: "4k–5k",   count: 55, rangeStart: 4000  },
      { bin: "5k–6k",   count: 72, rangeStart: 5000  },
      { bin: "6k–7k",   count: 89, rangeStart: 6000  },
      { bin: "7k–8k",   count: 76, rangeStart: 7000  },
      { bin: "8k–9k",   count: 54, rangeStart: 8000  },
      { bin: "9k–10k",  count: 35, rangeStart: 9000  },
      { bin: "10k–11k", count: 21, rangeStart: 10000 },
      { bin: "11k–12k", count: 12, rangeStart: 11000 },
      { bin: "12k+",    count: 6,  rangeStart: 12000 },
    ],
  },
  {
    key: "bpm",
    label: "Resting BPM",
    unit: "bpm",
    color: "#a53e62",
    mean: 72,
    median: 70,
    goalThreshold: 40,    // 40–60 is "athletic/healthy"
    goalLabel: "in healthy range (≤60)",
    alertText: "↑ Avg above optimal resting HR",
    data: [
      { bin: "40–50",  count: 12, rangeStart: 40 },
      { bin: "50–55",  count: 28, rangeStart: 50 },
      { bin: "55–60",  count: 45, rangeStart: 55 },
      { bin: "60–65",  count: 66, rangeStart: 60 },
      { bin: "65–70",  count: 82, rangeStart: 65 },
      { bin: "70–75",  count: 74, rangeStart: 70 },
      { bin: "75–80",  count: 52, rangeStart: 75 },
      { bin: "80–85",  count: 31, rangeStart: 80 },
      { bin: "85–90",  count: 14, rangeStart: 85 },
      { bin: "90+",    count: 7,  rangeStart: 90 },
    ],
  },
  {
    key: "water",
    label: "Water Intake",
    unit: "ml",
    color: "#625fa0",
    mean: 1650,
    median: 1500,
    goalThreshold: 2000,
    goalLabel: "meet 2L goal",
    alertText: "↓ Most employees under-hydrated",
    data: [
      { bin: "0–500",    count: 6,  rangeStart: 0    },
      { bin: "500–750",  count: 11, rangeStart: 500  },
      { bin: "750–1k",   count: 19, rangeStart: 750  },
      { bin: "1k–1.25k", count: 34, rangeStart: 1000 },
      { bin: "1.25–1.5k",count: 56, rangeStart: 1250 },
      { bin: "1.5–1.75k",count: 71, rangeStart: 1500 },
      { bin: "1.75–2k",  count: 63, rangeStart: 1750 },
      { bin: "2k–2.25k", count: 40, rangeStart: 2000 },
      { bin: "2.25–2.5k",count: 22, rangeStart: 2250 },
      { bin: "2.5k+",    count: 9,  rangeStart: 2500 },
    ],
  },
  {
    key: "calories",
    label: "Calories Burned",
    unit: "kcal",
    color: "#ae7244",
    mean: 420,
    median: 390,
    goalThreshold: 500,
    goalLabel: "meet 500 kcal goal",
    alertText: "↓ Avg active burn below target",
    data: [
      { bin: "0–100",    count: 5,  rangeStart: 0   },
      { bin: "100–200",  count: 10, rangeStart: 100 },
      { bin: "200–300",  count: 24, rangeStart: 200 },
      { bin: "300–400",  count: 58, rangeStart: 300 },
      { bin: "400–500",  count: 84, rangeStart: 400 },
      { bin: "500–600",  count: 61, rangeStart: 500 },
      { bin: "600–700",  count: 38, rangeStart: 600 },
      { bin: "700–800",  count: 19, rangeStart: 700 },
      { bin: "800–900",  count: 9,  rangeStart: 800 },
      { bin: "900+",     count: 4,  rangeStart: 900 },
    ],
  },
];

function getBarColor(index: number, total: number, hex: string): string {
  const mid = (total - 1) / 2;
  const dist = Math.abs(index - mid) / mid;
  const opacity = dist < 0.2 ? 1 : dist < 0.5 ? 0.85 : dist < 0.75 ? 0.65 : 0.4;
  return hex + Math.round(opacity * 255).toString(16).padStart(2, "0");
}

const CustomTooltip = ({
  active,
  payload,
  label,
  unit,
  color,
}: {
  active?: boolean;
  payload?: { value: number }[];
  label?: string;
  unit: string;
  color: string;
}) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="custom-tooltip">
      <div className="tooltip-month">{label} {unit}</div>
      <div className="tooltip-row">
        <div className="tooltip-dot" style={{ background: color }} />
        <span className="tooltip-name">Employees</span>
        <span className="tooltip-val" style={{ color }}>{payload[0].value}</span>
      </div>
    </div>
  );
};

export default function DistributionCard({
  title = "Activity Distribution",
  subtitle = "Frequency distribution of health metrics across all employees",
  metrics = METRICS,
  loading = false,
}: DistributionCardProps) {
  const [activeKey, setActiveKey] = useState(metrics[0]?.key ?? "");

  const metric = metrics.find((m) => m.key === activeKey) ?? metrics[0];
  const color = metric.color ?? "#6DCDB3";

  const total = metric.data.reduce((s, d) => s + d.count, 0);

  const meanBin = metric.data.find(
    (d, i) =>
      d.rangeStart <= metric.mean &&
      (metric.data[i + 1] ? metric.data[i + 1].rangeStart > metric.mean : true)
  );

  const meetGoal =
    metric.goalThreshold !== undefined
      ? metric.data
          .filter((d) => d.rangeStart >= metric.goalThreshold!)
          .reduce((s, d) => s + d.count, 0)
      : null;

  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="dist-card"
      shadow="xs"
      
    >
      <div className="dist-card-header">
        <div className="card-header">
          <h2 className="card-title">{title}</h2>
          <p className="card-subtitle">{subtitle}</p>
        </div>
        <div className="dist-tabs">
          {metrics.map((m) => (
              <button
                key={m.key}
                className={`dist-tab${activeKey === m.key ? " dist-tab--active" : ""}`}
                style={
                  activeKey === m.key
                    ? { borderColor: m.color, color: m.color }
                    : {}
                }
                onClick={() => setActiveKey(m.key)}
              >
                {m.label}
              </button>
            ))}
          </div>
        </div>

      {loading ? (
        <div className="keywords-card__loading">Loading…</div>
      ) : (
        <>
          {/* Legend row */}
          <div className="legend-row">
            <div className="legend-item">
              <div className="legend-dot" style={{ background: color }} />
              Frequency
            </div>
            <div className="legend-item dist-stat">
              <span className="dist-stat__label">Mean</span>
              <span className="dist-stat__value" style={{ color: "#E76E51" }}>
                {metric.mean.toLocaleString()} {metric.unit}
              </span>
            </div>
            <div className="legend-item dist-stat">
              <span className="dist-stat__label">Median</span>
              <span className="dist-stat__value" style={{ color: "#F3A161" }}>
                {metric.median.toLocaleString()} {metric.unit}
              </span>
            </div>
            {metric.alertText && (
              <span className="trend-label trend-label--warning">
                {metric.alertText}
              </span>
            )}
          </div>

          {/* Chart */}
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={metric.data}
                margin={{ top: 16, right: 4, bottom: 0, left: -18 }}
                barCategoryGap="4%"
              >
                <CartesianGrid vertical={false} stroke="rgba(0,0,0,0.05)" />
                <XAxis
                  dataKey="bin"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#6b7a90", fontSize: 11, fontFamily: "Inter, sans-serif" }}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#6b7a90", fontSize: 11, fontFamily: "Inter, sans-serif" }}
                />
                <Tooltip
                  content={
                    <CustomTooltip unit={metric.unit} color={color} />
                  }
                  cursor={{ fill: "rgba(0,0,0,0.04)" }}
                />
                {meanBin && (
                  <ReferenceLine
                    x={meanBin.bin}
                    stroke="#E76E51"
                    strokeWidth={1.5}
                    strokeDasharray="4 3"
                    label={{
                      value: "Mean",
                      position: "top",
                      fill: "#E76E51",
                      fontSize: 11,
                      fontFamily: "Inter, sans-serif",
                    }}
                  />
                )}
                <Bar dataKey="count" radius={[3, 3, 0, 0]}>
                  {metric.data.map((_, i) => (
                    <Cell
                      key={i}
                      fill={getBarColor(i, metric.data.length, color.slice(0, 7))}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Footer */}
          <div className="dist-footer">
            <span className="dist-footer__stat">
              <span className="dist-footer__num">{total}</span> employees
            </span>
            {meetGoal !== null && (
              <>
                <span className="dist-footer__divider" />
                <span className="dist-footer__stat">
                  <span className="dist-footer__num">{meetGoal}</span>{" "}
                  {metric.goalLabel}
                </span>
                <span className="dist-footer__divider" />
                <span className="dist-footer__stat">
                  <span className="dist-footer__num">
                    {Math.round((meetGoal / total) * 100)}%
                  </span>{" "}
                  compliance
                </span>
              </>
            )}
          </div>
        </>
      )}
    </Card>
  );
}