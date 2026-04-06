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

const hashString = (value: string) => {
  let hash = 0;
  for (let index = 0; index < value.length; index += 1) {
    hash = (hash * 31 + value.charCodeAt(index)) % 100000;
  }
  return Math.abs(hash);
};

const getIntervalSeed = (range: TimeInterval, metric: AggregateMetricKey) =>
  hashString(
    `${metric}:${range.granularity}:${range.start.toISOString()}:${range.end.toISOString()}`,
  );

const clampValue = (value: number, min = 5, max = 98) =>
  Math.max(min, Math.min(max, value));

const USE_BACKEND_METRIC_INSIGHTS =
  import.meta.env.VITE_USE_BACKEND_METRIC_INSIGHTS !== "false";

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
  avg_water_intake: {
    metric: "avg_water_intake",
    title: "Average Water Intake",
    unit: "mL",
    color: "#625fa0",
    distributionLabel: "Water Intake",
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
    unit: "%",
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
  range: TimeInterval,
  metric: AggregateMetricKey,
): MetricDistributionInsight => {
  const config = getMetricConfig(metric);
  const seed = getIntervalSeed(range, metric);
  const base = 8 + (seed % 9);
  const step = 5 + (seed % 7);
  const offset = seed % 6;
  const bins = [0, 20, 40, 60, 80];
  const counts = bins.map((_, index) =>
    clampValue(base + index * step + ((offset + index * 3) % 5) - 2, 3, 40),
  );
  const mean = clampValue(45 + (seed % 25));
  const median = clampValue(mean - 3 + (seed % 7) - 3);
  const goalThreshold = clampValue(60 + (seed % 16), 50, 85);

  return [
    {
      key: metric,
      label: config.distributionLabel,
      unit: config.unit,
      color: config.color,
      mean,
      median,
      goalThreshold,
      goalLabel: "at target",
      data: bins.map((rangeStart, index) => ({
        bin: `${rangeStart}-${rangeStart + 20}`,
        count: counts[index] ?? counts[counts.length - 1] ?? 10,
        rangeStart,
      })),
    },
  ];
};

const buildMockTrend = (
  range: TimeInterval,
  metric: AggregateMetricKey,
): MetricTrendInsight => {
  const config = getMetricConfig(metric);
  const seed = getIntervalSeed(range, metric);
  const labelSeed = seed % 11;
  const points = Array.from({ length: 7 }, (_, index) => {
    const wave = Math.sin((seed + index * 13) / 9) * 5;
    const trend = index * (range.granularity === "year" ? 1.4 : 0.8);
    return clampValue(48 + labelSeed + wave + trend, 10, 96);
  });
  const latest = points[points.length - 1];
  const previous = points[points.length - 2] ?? latest;
  const delta = latest - previous;
  const formattedDelta = delta.toFixed(1);

  const labels =
    range.granularity === "year"
      ? ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"]
      : ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

  return {
    series: [
      {
        key: "value",
        label: config.title,
        color: config.color,
      },
    ],
    chartData: [
      { label: labels[0], value: points[0] },
      { label: labels[1], value: points[1] },
      { label: labels[2], value: points[2] },
      { label: labels[3], value: points[3] },
      { label: labels[4], value: points[4] },
      { label: labels[5], value: points[5] },
      { label: labels[6], value: points[6] },
    ],
    segments: [
      {
        key: "value",
        label: "Latest vs previous",
        value: latest,
        dir: delta > 0 ? "up" : delta < 0 ? "down" : "flat",
        change: `${delta > 0 ? "+" : ""}${formattedDelta} ${config.unit}`.trim(),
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
  if (!USE_BACKEND_METRIC_INSIGHTS) {
    return buildMockDistribution(range, metric);
  }

  try {
    return await fetchMetricDistributionFromBackend(range, metric);
  } catch {
    return buildMockDistribution(range, metric);
  }
};

export const fetchMetricTrendInsight = async (
  range: TimeInterval,
  metric: AggregateMetricKey,
): Promise<MetricTrendInsight> => {
  if (!USE_BACKEND_METRIC_INSIGHTS) {
    return buildMockTrend(range, metric);
  }

  try {
    return await fetchMetricTrendFromBackend(range, metric);
  } catch {
    return buildMockTrend(range, metric);
  }
};

export const getMetricInsightConfig = getMetricConfig;
