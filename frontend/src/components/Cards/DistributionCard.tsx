import { useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  ReferenceLine,
} from "recharts";
import { Card } from "@mantine/core";
import "../../styles/index.css";
import { DistributionMetric } from "../../types/distribution";

export type { DistributionBin, DistributionMetric } from "../../types/distribution";

type DistributionCardProps = {
  title?: string;
  subtitle?: string;
  metrics?: DistributionMetric[];
  activeMetricKey?: string;
  onActiveMetricKeyChange?: (key: string) => void;
  loading?: boolean;
};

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
  metrics = [],
  activeMetricKey,
  onActiveMetricKeyChange,
  loading = false,
}: DistributionCardProps) {
  const [uncontrolledActiveKey, setUncontrolledActiveKey] = useState("");
  const resolvedActiveKey = activeMetricKey ?? uncontrolledActiveKey;

  const metric = metrics.find((m) => m.key === resolvedActiveKey) ?? metrics[0];
  const color = metric?.color ?? "#6DCDB3";

  const total = metric?.data.reduce((s, d) => s + d.count, 0) ?? 0;

  const meanBin = metric?.data.find(
    (d, i) =>
      d.rangeStart <= metric.mean &&
      (metric.data[i + 1] ? metric.data[i + 1].rangeStart > metric.mean : true)
  );

  const goalThreshold = metric?.goalThreshold;
  const meetGoal =
    goalThreshold !== undefined
      ? metric.data
          .filter((d) => d.rangeStart >= goalThreshold)
          .reduce((s, d) => s + d.count, 0)
      : null;

  const handleMetricChange = (key: string) => {
    onActiveMetricKeyChange?.(key);
    if (activeMetricKey === undefined) {
      setUncontrolledActiveKey(key);
    }
  };

  // Custom shape component to replace deprecated Cell
  const CustomBarShape = (props: any) => {
    const { x, y, width, height, index } = props;
    const barColor = getBarColor(index, metric?.data.length ?? 0, color.slice(0, 7));
    return (
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        fill={barColor}
        rx="3"
        ry="3"
      />
    );
  };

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
                className={`dist-tab${metric?.key === m.key ? " dist-tab--active" : ""}`}
                style={
                  metric?.key === m.key
                    ? { borderColor: m.color, color: m.color }
                    : {}
                }
                onClick={() => handleMetricChange(m.key)}
              >
                {m.label}
              </button>
            ))}
          </div>
        </div>

      {loading ? (
        <div className="keywords-card__loading">Loading…</div>
      ) : !metric ? (
        <div className="keywords-card__loading">No data</div>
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
                <Bar dataKey="count" shape={<CustomBarShape />} />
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
                    {total > 0 ? Math.round((meetGoal / total) * 100) : 0}%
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