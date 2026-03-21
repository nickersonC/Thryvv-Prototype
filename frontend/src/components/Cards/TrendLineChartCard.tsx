import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { Card } from "@mantine/core";
import {
  TrendDataPoint,
  TrendSegment,
  SeriesConfig,
} from "../../types/trendLineChart";

type TooltipEntry = {
  dataKey: string;
  value: number;
};

type CustomTooltipProps = {
  active?: boolean;
  payload?: TooltipEntry[];
  label?: string;
  series: SeriesConfig[];
};

const CustomTooltip = ({
  active,
  payload,
  label,
  series,
}: CustomTooltipProps) => {
  if (!active || !payload?.length) return null;

  const colorMap = Object.fromEntries(series.map((s) => [s.key, s.color]));
  const labelMap = Object.fromEntries(series.map((s) => [s.key, s.label]));

  const sorted = series
    .map((s) => payload.find((entry) => entry.dataKey === s.key))
    .filter((entry): entry is TooltipEntry => Boolean(entry));

  return (
    <div className="custom-tooltip">
      <div className="tooltip-month">{label}</div>
      {sorted.map((entry) => (
        <div key={entry.dataKey} className="tooltip-row">
          <div
            className="tooltip-dot"
            style={{ background: colorMap[entry.dataKey] }}
          />
          <span className="tooltip-name">
            {labelMap[entry.dataKey] ?? entry.dataKey}
          </span>
          <span
            className="tooltip-val"
            style={{ color: colorMap[entry.dataKey] }}
          >
            {entry.value != null ? `${entry.value}%` : "—"}
          </span>
        </div>
      ))}
    </div>
  );
};

type TrendLineChartCardProps = {
  title?: string;
  subtitle?: string;
  chartData?: TrendDataPoint[];
  segments?: TrendSegment[];
  series: SeriesConfig[];
  loading?: boolean;
  alertText?: string | null;
};

export default function TrendLineChartCard({
  title = "Trends",
  subtitle = "Anonymised trend data",
  chartData = [],
  segments = [],
  series,
  loading = false,
  alertText,
}: TrendLineChartCardProps) {
  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="chart-card"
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
            {segments.map((segment) => {
              const cfg = series.find((s) => s.key === segment.key);
              return (
                <div key={segment.key} className="legend-item">
                  <div
                    className="legend-dot"
                    style={{ background: cfg?.color ?? "#999" }}
                  />
                  {segment.label}
                </div>
              );
            })}
            {alertText && (
              <span className="trend-label trend-label--warning">
                {alertText}
              </span>
            )}
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={chartData}
                margin={{ top: 8, right: 4, bottom: 0, left: -18 }}
              >
                <CartesianGrid
                  vertical={false}
                  stroke="rgba(0,0,0,0.05)"
                  strokeDasharray="4 4"
                />
                <XAxis
                  dataKey="label"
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
                  ticks={[0, 20, 40, 60, 80, 100]}
                  domain={[0, 100]}
                />
                <Tooltip
                  content={<CustomTooltip series={series} />}
                  cursor={{ stroke: "rgba(0,0,0,0.08)", strokeWidth: 1 }}
                />
                {series.map((s) => (
                  <Line
                    key={s.key}
                    type="monotone"
                    dataKey={s.key}
                    stroke={s.color}
                    strokeWidth={2}
                    dot={false}
                    activeDot={{ r: 4 }}
                    connectNulls
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </Card>
  );
}
