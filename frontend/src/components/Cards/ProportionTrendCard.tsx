import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { Card } from "@mantine/core";
import {
  ProportionPoint,
  ProportionSegment,
  ProportionSeriesKey,
} from "../../types/proportionChart";
import "../../styles/index.css";

const colors: Record<ProportionSeriesKey, string> = {
  low: "#6DCDB3",
  moderate: "#F3A161",
  high: "#E76E51",
};

type TooltipEntry = {
  dataKey: ProportionSeriesKey;
  value: number;
};

type CustomTooltipProps = {
  active?: boolean;
  payload?: readonly TooltipEntry[];
  label?: string | number;
  labelMap: Record<ProportionSeriesKey, string>;
};

type ProportionCardProps = {
  title?: string;
  subtitle?: string;
  chartData?: ProportionPoint[];
  segments?: ProportionSegment[];
  loading?: boolean;
  alertText?: string;
};

const CustomTooltip = ({
  active,
  payload,
  label,
  labelMap,
}: CustomTooltipProps) => {
  if (!active || !payload?.length) return null;

  const order: ProportionSeriesKey[] = ["high", "moderate", "low"];
  const sorted = order
    .map((key) => payload.find((entry) => entry.dataKey === key))
    .filter((entry): entry is TooltipEntry => Boolean(entry));

  return (
    <div className="custom-tooltip">
      <div className="tooltip-month">{label}</div>
      {sorted.map((entry) => (
        <div key={entry.dataKey} className="tooltip-row">
          <div
            className="tooltip-dot"
            style={{ background: colors[entry.dataKey] }}
          />
          <span className="tooltip-name">{labelMap[entry.dataKey]}</span>
          <span
            className="tooltip-val"
            style={{ color: colors[entry.dataKey] }}
          >
            {entry.value}%
          </span>
        </div>
      ))}
    </div>
  );
};

type ProportionTrendCardProps = ProportionCardProps;

export default function ProportionTrendCard({
  title = "Burnout Risk",
  subtitle = "Overall risk based on survey and behavioral indicators",
  chartData = [],
  segments = [],
  loading = false,
  alertText = "⚠ High risk peaked Jun–Aug",
}: ProportionTrendCardProps) {
  const tooltipLabelMap: Record<ProportionSeriesKey, string> = {
    low: "Low",
    moderate: "Moderate",
    high: "High",
    ...Object.fromEntries(segments.map(item => [item.key, item.label])),
  };
  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="burnout-card"
      shadow="xs"
    >
      <div className="card-header">
        <h2 className="card-title">{title}</h2>
        <p className="card-subtitle">{subtitle}</p>
      </div>

      {loading ? (
        <div className="keywords-card__loading">Loading...</div>
      ) : (
        <>
          <div className="legend-row">
            {segments.map((segment) => (
              <div key={segment.key} className="legend-item">
                <div
                  className="legend-dot"
                  style={{ background: colors[segment.key] }}
                />
                {segment.label}
              </div>
            ))}
            <span className="trend-label trend-label--warning">
              {alertText}
            </span>
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chartData}
                margin={{ top: 8, right: 4, bottom: 0, left: -18 }}
              >
                <defs>
                  {(["low", "moderate", "high"] as ProportionSeriesKey[]).map(
                    (key) => (
                      <linearGradient
                        key={key}
                        id={`grad-${key}`}
                        x1="0"
                        y1="0"
                        x2="0"
                        y2="1"
                      >
                        <stop
                          offset="0%"
                          stopColor={colors[key]}
                          stopOpacity={0.45}
                        />
                        <stop
                          offset="100%"
                          stopColor={colors[key]}
                          stopOpacity={0.08}
                        />
                      </linearGradient>
                    ),
                  )}
                </defs>
                <CartesianGrid vertical={false} stroke="rgba(0,0,0,0.05)" />
                <XAxis
                  dataKey="month"
                  axisLine={false}
                  tickLine={false}
                  tick={{
                    fill: "#6b7a90",
                    fontSize: 12,
                    fontFamily: "Inter, sans-serif",
                  }}
                />
                <YAxis
                  tickFormatter={(value: number) => `${value}%`}
                  axisLine={false}
                  tickLine={false}
                  tick={{
                    fill: "#6b7a90",
                    fontSize: 11,
                    fontFamily: "Inter, sans-serif",
                  }}
                  ticks={[0, 25, 50, 75, 100]}
                  domain={[0, 100]}
                />
                <Tooltip
                  content={(props) => (
                    <CustomTooltip {...props} labelMap={tooltipLabelMap} />
                  )}
                  cursor={{ stroke: "rgba(0,0,0,0.08)", strokeWidth: 1 }}
                />
                <Area
                  type="monotone"
                  dataKey="low"
                  stackId="1"
                  stroke={colors.low}
                  strokeWidth={1.5}
                  fill="url(#grad-low)"
                />
                <Area
                  type="monotone"
                  dataKey="moderate"
                  stackId="1"
                  stroke={colors.moderate}
                  strokeWidth={1.5}
                  fill="url(#grad-moderate)"
                />
                <Area
                  type="monotone"
                  dataKey="high"
                  stackId="1"
                  stroke={colors.high}
                  strokeWidth={1.5}
                  fill="url(#grad-high)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </Card>
  );
}
