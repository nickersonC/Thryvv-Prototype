export type ProportionSeriesKey = "low" | "moderate" | "high";

export type ProportionPoint = {
  month: string;
  low: number;
  moderate: number;
  high: number;
};

export type ProportionSegment = {
  key: ProportionSeriesKey;
  label: string;
  value: number;
  dir: "up" | "down" | "flat";
  change: string;
};

export type ProportionData = {
  chartData: ProportionPoint[];
  segments: ProportionSegment[];
  alertText?: string;
};

export type ProportionSummaryResponse = {
  chart_data?: ProportionData["chartData"];
  segments?: ProportionData["segments"];
  alert_text?: string;
};
