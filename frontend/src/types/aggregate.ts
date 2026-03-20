export type AggregateData = {
  title: string;
  value: number | null;
  change: number | null;
};

export type AggregateMetricKey =
  | "engagement_score"
  | "overall_mood"
  | "active_users"
  | "course_completion"
  | "steps_count";
