import { TimeInterval } from "../../types/timeInterval";
import { AggregateMetricKey } from "../../types/aggregate";
import {
  MetricDistributionInsight,
  MetricInsightConfig,
  MetricTrendInsight,
} from "../../types/metricInsights";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

const getInclusiveEndDate = (range: TimeInterval) => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);
  return inclusiveEnd;
};

export const METRIC_INSIGHT_CONFIGS: Record<
  AggregateMetricKey,
  MetricInsightConfig
> = {
  engagement_score: {
    metric: "engagement_score",
    title: "Engagement Rate",
    unit: "%",
    color: "#79E0C8",
    distributionLabel: "Engagement",
  },
  overall_mood: {
    metric: "overall_mood",
    title: "Overall Mood",
    unit: "/10",
    color: "#8A86E1",
    distributionLabel: "Mood",
  },
  active_users: {
    metric: "active_users",
    title: "Active Users",
    unit: "%",
    color: "#6DCDB3",
    distributionLabel: "Active Users",
  },
  course_completion: {
    metric: "course_completion",
    title: "Course Completion",
    unit: "%",
    color: "#6DCDB3",
    distributionLabel: "Completion",
  },
  steps_count: {
    metric: "steps_count",
    title: "Steps Count",
    unit: "",
    color: "#6DCDB3",
    distributionLabel: "Steps",
  },
  avg_steps: {
    metric: "avg_steps",
    title: "Average Steps",
    unit: "",
    color: "#79E0C8",
    distributionLabel: "Steps",
  },
  total_steps: {
    metric: "total_steps",
    title: "Total Steps",
    unit: "",
    color: "#79E0C8",
    distributionLabel: "Steps",
  },
  steps_log_rate: {
    metric: "steps_log_rate",
    title: "Users Who Log Steps",
    unit: "%",
    color: "#79E0C8",
    distributionLabel: "Users",
  },
  avg_calories: {
    metric: "avg_calories",
    title: "Average Calories Burned",
    unit: "kCal",
    color: "#E65889",
    distributionLabel: "Calories",
  },
  tracker_log_rate: {
    metric: "tracker_log_rate",
    title: "Tracker Log Rate",
    unit: "%",
    color: "#79E0C8",
    distributionLabel: "Users",
  },
  avg_wellness: {
    metric: "avg_wellness",
    title: "Average Wellness",
    unit: "/100",
    color: "#E65889",
    distributionLabel: "Wellness",
  },
  avg_energy: {
    metric: "avg_energy",
    title: "Average Energy",
    unit: "/10",
    color: "#79E0C8",
    distributionLabel: "Energy",
  },
  avg_sleep: {
    metric: "avg_sleep",
    title: "Average Sleep",
    unit: "hrs",
    color: "#8A86E1",
    distributionLabel: "Sleep",
  },
  community_visitors: {
    metric: "community_visitors",
    title: "Community Visitors",
    unit: "%",
    color: "#79E0C8",
    distributionLabel: "Visitors",
  },
  community_engagement: {
    metric: "community_engagement",
    title: "Community Engagement",
    unit: "%",
    color: "#8A86E1",
    distributionLabel: "Engagement",
  },
  community_posters: {
    metric: "community_posters",
    title: "Community Posters",
    unit: "%",
    color: "#E65889",
    distributionLabel: "Posters",
  },
  community_total_posts: {
    metric: "community_total_posts",
    title: "Community Total Posts",
    unit: "",
    color: "#E65889",
    distributionLabel: "Posts",
  },
  course_enrollment_rate: {
    metric: "course_enrollment_rate",
    title: "Course Enrollment Rate",
    unit: "%",
    color: "#79E0C8",
    distributionLabel: "Enrollment",
  },
  avg_course_progress: {
    metric: "avg_course_progress",
    title: "Average Course Progress",
    unit: "%",
    color: "#8A86E1",
    distributionLabel: "Progress",
  },
  avg_course_completion_days: {
    metric: "avg_course_completion_days",
    title: "Average Completion Time",
    unit: "days",
    color: "#E65889",
    distributionLabel: "Completion Time",
  },
};

const getMetricConfig = (metric: AggregateMetricKey): MetricInsightConfig => {
  return (
    METRIC_INSIGHT_CONFIGS[metric] ?? METRIC_INSIGHT_CONFIGS.engagement_score
  );
};

const buildMockDistribution = (
  metric: AggregateMetricKey,
): MetricDistributionInsight => {
  const config = getMetricConfig(metric);

  return [
    {
      key: metric,
      label: config.distributionLabel,
      unit: config.unit,
      color: config.color,
      mean: 62,
      median: 60,
      goalThreshold: 70,
      goalLabel: "at target",
      data: [
        { bin: "0-20", count: 5, rangeStart: 0 },
        { bin: "20-40", count: 14, rangeStart: 20 },
        { bin: "40-60", count: 24, rangeStart: 40 },
        { bin: "60-80", count: 34, rangeStart: 60 },
        { bin: "80-100", count: 21, rangeStart: 80 },
      ],
    },
  ];
};

const buildMockTrend = (metric: AggregateMetricKey): MetricTrendInsight => {
  const config = getMetricConfig(metric);
  const points = [54, 56, 58, 59, 63, 66, 68];
  const latest = points[points.length - 1];
  const previous = points[points.length - 2] ?? latest;
  const delta = latest - previous;

  return {
    series: [
      {
        key: "value",
        label: config.title,
        color: config.color,
      },
    ],
    chartData: [
      { label: "Mon", value: points[0] },
      { label: "Tue", value: points[1] },
      { label: "Wed", value: points[2] },
      { label: "Thu", value: points[3] },
      { label: "Fri", value: points[4] },
      { label: "Sat", value: points[5] },
      { label: "Sun", value: points[6] },
    ],
    segments: [
      {
        key: "value",
        label: "Latest vs previous",
        value: latest,
        dir: delta > 0 ? "up" : delta < 0 ? "down" : "flat",
        change: `${delta > 0 ? "+" : ""}${delta} ${config.unit}`.trim(),
      },
    ],
    alertText: null,
  };
};

// Placeholder backend API function for distribution insight.
// Keep this signature when backend endpoint is ready.
const fetchMetricDistributionFromBackend = (
  range: TimeInterval,
  metric: AggregateMetricKey,
): Promise<MetricDistributionInsight> => {
  const inclusiveEnd = getInclusiveEndDate(range);

  return requestJson<MetricDistributionInsight>(
    "/aggregate-insights/distribution/",
    {
      authRequired: false,
      includeAuthHeader: true,
      params: {
        start_date: toISODate(range.start),
        end_date: toISODate(inclusiveEnd),
        granularity: range.granularity,
        metric,
      },
    },
  );
};

// Placeholder backend API function for trend insight.
// Keep this signature when backend endpoint is ready.
const fetchMetricTrendFromBackend = (
  range: TimeInterval,
  metric: AggregateMetricKey,
): Promise<MetricTrendInsight> => {
  const inclusiveEnd = getInclusiveEndDate(range);

  return requestJson<MetricTrendInsight>("/aggregate-insights/trend/", {
    authRequired: false,
    includeAuthHeader: true,
    params: {
      start_date: toISODate(range.start),
      end_date: toISODate(inclusiveEnd),
      granularity: range.granularity,
      metric,
    },
  });
};

export const fetchMetricDistributionInsight = async (
  range: TimeInterval,
  metric: AggregateMetricKey,
): Promise<MetricDistributionInsight> => {
  try {
    return await fetchMetricDistributionFromBackend(range, metric);
  } catch {
    return buildMockDistribution(metric);
  }
};

export const fetchMetricTrendInsight = async (
  range: TimeInterval,
  metric: AggregateMetricKey,
): Promise<MetricTrendInsight> => {
  try {
    return await fetchMetricTrendFromBackend(range, metric);
  } catch {
    return buildMockTrend(metric);
  }
};

export const getMetricInsightConfig = getMetricConfig;
