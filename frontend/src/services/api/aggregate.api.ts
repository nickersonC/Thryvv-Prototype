import { TimeInterval } from "../../types/timeInterval";
import { AggregateData, AggregateMetricKey } from "../../types/aggregate";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

// Strategy for fetching aggregate metrics: metric key + title are passed in, so a single function can handle the request logic for all aggregate cards
// - Why used: allows one fetch flow to support multiple dashboard cards that follow the same pattern of aggregate metrics, reduces boilerplate
// - Extensibility?maintainability: adding a new aggregate card usually means adding a new metric key and small wrapper, instead of duplicating the request logic
const fetchAggregateMetric = async (
  range: TimeInterval,
  metric: AggregateMetricKey,
  title: string,
): Promise<AggregateData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const data = await requestJson<{
    value?: number | null;
    change?: number | null;
  }>("/aggregate-stats/", {
    authRequired: false,
    includeAuthHeader: true,
    params: {
      start_date: toISODate(range.start),
      end_date: toISODate(inclusiveEnd),
      granularity: range.granularity,
      metric,
    },
  }).catch((error: Error) => {
    throw new Error(error.message || `Failed to fetch ${metric}`);
  });

  return {
    title,
    value: data?.value ?? null,
    change: data?.change ?? null,
  };
};

export const fetchEngagementScore = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "engagement_score", "Engagement Score");

export const fetchMoodScore = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "overall_mood", "Overall Mood");

export const fetchActiveUsers = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "active_users", "Active Users");

export const fetchTrackerLogRate = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "tracker_log_rate", "Tracker Log Rate");

export const fetchAvgWellness = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_wellness", "Average Wellness");

export const fetchAvgEnergy = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_energy", "Average Energy");

export const fetchAvgSleep = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_sleep", "Average Sleep");

export const fetchCommunityVisitors = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "community_visitors", "Users Who Visit");

export const fetchCommunityEngagement = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "community_engagement", "Users Who Engage");

export const fetchCommunityPosters = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "community_posters", "Users Who Post");

export const fetchCommunityTotalPosts = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "community_total_posts", "Total Posts");

export const fetchBPSScore = async (
  range: TimeInterval,
): Promise<AggregateData> => {
  return fetchAggregateMetric(range, "engagement_score", "BPS Score");
};
export const fetchAvgSteps = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_steps", "Average Steps");

export const fetchTotalSteps = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "total_steps", "Total Steps");

export const fetchStepsScore = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "steps_count", "Steps Count");

const mockAggregateMetric = (
  title: string,
  value = 0,
  change = 0,
): AggregateData => ({
  title,
  value,
  change,
});

export const fetchEnrollmentRate = async (
  _range: TimeInterval,
): Promise<AggregateData> => mockAggregateMetric("Enrollment Rate", 0, 0);

export const fetchAverageCompletionTime = async (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(
    range,
    "avg_course_completion_days",
    "Average Completion Time",
  );

export const fetchBestPerformingCourse = async (
  _range: TimeInterval,
): Promise<AggregateData> =>
  mockAggregateMetric("Best Performing Course", 0, 0);
export const fetchStepsLogRate = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "steps_log_rate", "Users Who Log Steps");

export const fetchAvgCalories = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_calories", "Average Calories Burned");

export const fetchCourseCompletionScore = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "course_completion", "Course Completion Score");

export const fetchCourseEnrollmentRate = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(
    range,
    "course_enrollment_rate",
    "Course Enrollment Rate",
  );

export const fetchAvgCourseProgress = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_course_progress", "Average Course Progress");

export const fetchAvgCourseCompletionDays = (
  range: TimeInterval,
): Promise<AggregateData> =>
  fetchAggregateMetric(
    range,
    "avg_course_completion_days",
    "Average Completion Time",
  );

export const fetchAvgWaterIntake = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "avg_water_intake", "Average Water Intake");
