export type WellnessSeriesKey = "low" | "moderate" | "high";

export type WellnessPoint = {
  month: string;
  low: number;
  moderate: number;
  high: number;
};

export type WellnessScoreSegment = {
  key: WellnessSeriesKey;
  label: string;
  value: number;
  dir: "up" | "down" | "flat";
  change: string;
};

export type WellnessScoreData = {
  chartData: WellnessPoint[];
  segments: WellnessScoreSegment[];
  alertText?: string;
};

export type WellnessScoreSummaryResponse = {
  chart_data?: WellnessScoreData["chartData"];
  segments?: WellnessScoreData["segments"];
  alert_text?: string;
};