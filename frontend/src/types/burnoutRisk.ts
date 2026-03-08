export type BurnoutSeriesKey = "low" | "moderate" | "high";

export type BurnoutPoint = {
  month: string;
  low: number;
  moderate: number;
  high: number;
};

export type BurnoutSegment = {
  key: BurnoutSeriesKey;
  label: string;
  value: number;
  dir: "up" | "down" | "flat";
  change: string;
};

export type BurnoutRiskData = {
  chartData: BurnoutPoint[];
  segments: BurnoutSegment[];
  alertText?: string;
};

export type BurnoutRiskSummaryResponse = {
  chart_data?: BurnoutRiskData["chartData"];
  segments?: BurnoutRiskData["segments"];
  alert_text?: string;
};
