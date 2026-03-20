export type AggregateData = {
  title: string;
  value: number | null;
  change: number | null;
  loading?: boolean;
  icon?: string;
  iconBgColour?: string;
  unit?: string;
};

export type AggregateMetricKey =
  | "engagement_score"
  | "overall_mood"
  | "active_users"
  | "course_completion"
  | "steps_count"
  | "tracker_log_rate"
  | "avg_wellness"
  | "avg_energy"
  | "avg_sleep"
  | "community_visitors"
  | "community_engagement"
  | "community_posters"
  | "community_total_posts";
