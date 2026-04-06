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
  | "avg_steps"
  | "total_steps"
  | "steps_log_rate"
  | "avg_calories"
  | "avg_water_intake"
  | "tracker_log_rate"
  | "avg_wellness"
  | "avg_energy"
  | "avg_sleep"
  | "community_visitors"
  | "community_engagement"
  | "community_posters"
  | "community_total_posts"
  | "course_enrollment_rate"
  | "avg_course_progress"
  | "avg_course_completion_days";
