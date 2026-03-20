export type ParticipationSeriesKey =
  | "habitCheckins"
  | "communityPosts"
  | "moodCheckins";

export type ParticipationPoint = {
  month: string;
  habitCheckins: number;
  communityPosts: number;
  moodCheckins: number;
};

export type ParticipationSegment = {
  key: ParticipationSeriesKey;
  label: string;
  value: number;
  dir: "up" | "down" | "flat";
  change: string;
};

export type ParticipationTrendsData = {
  chartData: ParticipationPoint[];
  segments: ParticipationSegment[];
  alertText?: string;
};

export type ParticipationSummaryResponse = {
  chart_data?: ParticipationTrendsData["chartData"];
  segments?: ParticipationTrendsData["segments"];
  alert_text?: string;
};
