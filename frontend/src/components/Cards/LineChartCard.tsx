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

type ChartDataPoint = {
  label?: string;
  month?: string;
  [key: string]: any;
};

export type SeriesConfig = {
  key: string;
  label: string;
  color: string;
};

type SegmentInfo = {
  key: string;
  label: string;
  value?: number;
  dir?: "up" | "down" | "flat";
  change?: string;
};

type CustomTooltipProps = {
  active?: boolean;
  payload?: Array<{ dataKey: string; value: number }>;
  label?: string;
  series: SeriesConfig[];
  yAxisFormatter?: (value: number) => string;
};

const CustomTooltip = ({
  active,
  payload,
  label,
  series,
  yAxisFormatter,
}: CustomTooltipProps) => {
  if (!active || !payload?.length) return null;

  const colorMap = Object.fromEntries(series.map((s) => [s.key, s.color]));
  const labelMap = Object.fromEntries(series.map((s) => [s.key, s.label]));

  const sorted =
    series.length > 0
      ? series
          .map((s) => payload.find((entry) => entry.dataKey === s.key))
          .filter((entry): entry is { dataKey: string; value: number } =>
            Boolean(entry),
          )
      : payload.filter((entry): entry is { dataKey: string; value: number } =>
          Boolean(entry?.dataKey),
        );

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
            style={{ color: colorMap[entry.dataKey] ?? "#6b7280" }}
          >
            {entry.value != null
              ? yAxisFormatter
                ? yAxisFormatter(entry.value)
                : `${entry.value}%`
              : "—"}
          </span>
        </div>
      ))}
    </div>
  );
};

type LineChartCardProps = {
  title?: string;
  subtitle?: string;
  chartData?: ChartDataPoint[];
  segments?: SegmentInfo[];
  series?: SeriesConfig[];
  loading?: boolean;
  alertText?: string | null;
  dataKeyX?: string; // "label" or "month", defaults to "label"
  yAxisFormatter?: (value: number) => string; // e.g., (v) => `${v}%` or just raw numbers
  yAxisDomain?: [number, number] | "auto"; // [min, max] or calculate from data
};

export default function LineChartCard({
  title = "Trends",
  subtitle = "Chart data",
  chartData = [],
  segments = [],
  series = [],
  loading = false,
  alertText = null,
  dataKeyX = "label",
  yAxisFormatter = (value: number) => `${value}%`,
  yAxisDomain = "auto",
}: LineChartCardProps) {
  // Calculate dynamic Y-axis domain if "auto"
  let domain: [number, number] | undefined;
  if (yAxisDomain === "auto" && chartData.length > 0) {
    const allValues: number[] = [];
    series.forEach((s) => {
      chartData.forEach((point) => {
        const val = point[s.key];
        if (val != null) allValues.push(val);
      });
    });

    if (allValues.length > 0) {
      const maxValue = Math.max(...allValues);
      // Round up to nearest 50 for readability
      let max = Math.ceil(maxValue / 50) * 50;
      // Ensure at least some minimum
      if (max === 0) max = 50;
      domain = [0, max];
    }
  } else if (yAxisDomain !== "auto") {
    domain = yAxisDomain;
  }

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
                  {segment.value != null && (
                    <span
                      style={{
                        marginLeft: "6px",
                        fontSize: "12px",
                        fontWeight: 600,
                        color:
                          segment.dir === "up"
                            ? "#22c55e"
                            : segment.dir === "down"
                              ? "#ef4444"
                              : "#6b7280",
                      }}
                    >
                      {segment.dir === "up"
                        ? "↑"
                        : segment.dir === "down"
                          ? "↓"
                          : "→"}{" "}
                      {segment.change ?? segment.value}
                    </span>
                  )}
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
                  dataKey={dataKeyX}
                  axisLine={false}
                  tickLine={false}
                  tick={{
                    fill: "#6b7a90",
                    fontSize: 12,
                    fontFamily: "Inter, sans-serif",
                  }}
                />
                <YAxis
                  domain={domain}
                  tickFormatter={yAxisFormatter}
                  axisLine={false}
                  tickLine={false}
                  tick={{
                    fill: "#6b7a90",
                    fontSize: 12,
                    fontFamily: "Inter, sans-serif",
                  }}
                />
                <Tooltip
                  content={
                    <CustomTooltip
                      series={series}
                      yAxisFormatter={yAxisFormatter}
                    />
                  }
                />
                {series.map((s) => (
                  <Line
                    key={s.key}
                    type="monotone"
                    dataKey={s.key}
                    stroke={s.color}
                    dot={false}
                    isAnimationActive={false}
                    strokeWidth={2}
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
