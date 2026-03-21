/**
 * Generic types for configurable trend line charts.
 *
 * Both sentiment-trends and community-trends endpoints share the same
 * response shape — only the series keys differ.  These types let a
 * single TrendLineChartCard component render any set of named series.
 */

export type TrendDataPoint = {
  label: string;
  [seriesKey: string]: string | number | null;
};

export type TrendSegment = {
  key: string;
  label: string;
  value: number;
  dir: "up" | "down" | "flat";
  change: string;
};

export type TrendLineChartData = {
  chartData: TrendDataPoint[];
  segments: TrendSegment[];
  alertText?: string | null;
};

export type TrendLineChartSummaryResponse = {
  chart_data?: TrendDataPoint[];
  segments?: TrendSegment[];
  alert_text?: string | null;
};

export type SeriesConfig = {
  key: string;
  label: string;
  color: string;
};
