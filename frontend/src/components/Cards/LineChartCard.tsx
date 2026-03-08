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
  ParticipationPoint,
  ParticipationSegment,
  ParticipationSeriesKey,
} from "../../types/participationTrends";

const colors: Record<ParticipationSeriesKey, string> = {
  habitCheckins: "#79E0C8",
  communityPosts: "#8A86E1",
  moodCheckins: "#E65889",
};

type TooltipEntry = {
  dataKey: ParticipationSeriesKey;
  value: number;
};

type CustomTooltipProps = {
  active?: boolean;
  payload?: TooltipEntry[];
  label?: string;
  segments: ParticipationSegment[];
};

type LineChartCardProps = {
  title?: string;
  subtitle?: string;
  chartData?: ParticipationPoint[];
  segments?: ParticipationSegment[];
  loading?: boolean;
  alertText?: string;
};

const CustomTooltip = ({
  active,
  payload,
  label,
  segments,
}: CustomTooltipProps) => {
  if (!active || !payload?.length) return null;
  const order: ParticipationSeriesKey[] = [
    "habitCheckins",
    "communityPosts",
    "moodCheckins",
  ];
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
          <span className="tooltip-name">
            {segments.find((segment) => segment.key === entry.dataKey)?.label ??
              entry.dataKey}
          </span>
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

export default function LineChartCard({
  title = "Participation Trends",
  subtitle = "Anonymised engagement activity",
  chartData = [],
  segments = [],
  loading = false,
  alertText = "⚠ Engagement dipped May–Jun",
}: LineChartCardProps) {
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
                  ticks={[0, 20, 40, 60, 80, 100]}
                  domain={[0, 100]}
                />
                <Tooltip
                  content={<CustomTooltip segments={segments} />}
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
