import { AggregateMetricKey } from "../../types/aggregate";
import { DashboardComposition } from "../../types/widget";
import { getMetricInsightConfig } from "../api/metricInsights.api";

/**
 * Overview Dashboard Composition
 * Main landing page with comprehensive metrics across all domains
 */
export const overviewComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        {
          widgetId: "engagement-stat",
          key: "overview-engagement",
        },
        {
          widgetId: "avg-wellness-stat",
          key: "overall-wellness",
        },
        {
          widgetId: "active-users-stat",
          key: "overview-active-users",
        },
        {
          widgetId: "course-completion-stat",
          key: "overview-course-completion",
        },
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: [
        {
          widgetId: "participation-line-chart",
          key: "overview-participation-chart",
        },
        {
          widgetId: "topic-interest-pie-chart",
          key: "overview-topic-interest",
        },
      ],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: [
        {
          widgetId: "trending-keywords",
          key: "overview-trending-keywords",
        },
        {
          widgetId: "burnout-risk-proportion",
          key: "overview-burnout-risk",
        },
      ],
    },
  ],
};

/**
 * Physical Insights Dashboard Composition
 * Focused on physical health metrics and activity distribution
 */
export const physicalInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        {
          widgetId: "tracker-log-rate-stat",
          key: "physical-log-rate",
        },
        {
          widgetId: "avg-steps-stat",
          key: "physical-total-steps",
        },
        {
          widgetId: "total-steps-stat",
          key: "physical-average-steps",
        },
        {
          widgetId: "avg-water-intake-stat",
          key: "physical-average-water-intake",
        },
      ],
    },
    {
      key: "charts",
      className: "full-width-grid",
      style: { gridAutoRows: "600px" },
      widgets: [
        {
          widgetId: "physical-distribution",
          key: "physical-distribution",
        },
      ],
    },
  ],
};

/**
 * Sentiment Insights Dashboard Composition
 * Focused on emotional wellness, burnout risk, and sentiment distribution
 */
export const sentimentInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        {
          widgetId: "tracker-log-rate-stat",
          key: "sentiment-log-rate",
        },
        {
          widgetId: "avg-wellness-stat",
          key: "sentiment-wellness",
        },
        {
          widgetId: "avg-energy-stat",
          key: "sentiment-energy",
        },
        {
          widgetId: "avg-sleep-stat",
          key: "sentiment-sleep",
        },
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: [
        {
          widgetId: "sentiment-trends-line-chart",
          key: "sentiment-participation-chart",
          props: { title: "Sentiment Trends" },
        },
        {
          widgetId: "sentiment-distribution",
          key: "sentiment-distribution",
          props: { title: "Sentiment Distribution" },
        },
      ],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: [
        {
          widgetId: "mood-proportion",
          key: "sentiment-mood",
        },
        {
          widgetId: "burnout-risk-proportion",
          key: "sentiment-burnout",
        },
      ],
    },
  ],
};

export const communityInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        {
          widgetId: "community-visitors-stat",
          key: "community-visitors",
        },
        {
          widgetId: "community-engagement-stat",
          key: "community-engagement",
        },
        {
          widgetId: "community-posters-stat",
          key: "community-posters",
        },
        {
          widgetId: "community-total-posts-stat",
          key: "community-total-posts",
        },
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: [
        {
          widgetId: "community-trends-line-chart",
          key: "community-trends-chart",
        },
        {
          widgetId: "total-posting-line-chart",
          key: "community-posting-chart",
        },
      ],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: [
        {
          widgetId: "trending-keywords",
          key: "community-trending-keywords",
        },
        {
          widgetId: "topic-interest-pie-chart",
          key: "community-topic-interest",
        },
      ],
    },
  ],
};

export const courseInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        {
          widgetId: "course-enrollment-rate-stat",
          key: "course-enrollment-rate",
        },
        {
          widgetId: "course-completion-stat",
          key: "course-completion-rate",
          props: { title: "Completion Rate" },
        },
        {
          widgetId: "avg-completion-time-stat",
          key: "course-avg-completion-time",
        },
        {
          widgetId: "avg-course-progress-stat",
          key: "course-avg-progress",
        },
      ],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: [
        {
          widgetId: "trending-keywords",
          key: "trending-courses",
          props: { title: "Trending Courses" },
        },
        {
          widgetId: "course-rankings",
          key: "course-rankings",
        },
      ],
    },
    {
      key: "charts",
      className: "full-width-grid",
      style: { gridAutoRows: "600px" },
      widgets: [
        {
          widgetId: "course-completion-distribution",
          key: "course-completion-dist",
        },
      ],
    },
  ],
};

export const buildAggregateInsightsComposition = (
  metricKey: AggregateMetricKey,
): DashboardComposition => {
  const config = getMetricInsightConfig(metricKey);
  const showDistribution = metricKey !== "avg_water_intake";

  return {
    sections: [
      {
        key: "insights",
        className: showDistribution ? "charts-grid" : "full-width-grid",
        widgets: showDistribution
          ? [
              {
                widgetId: "metric-insight-distribution",
                key: `${metricKey}-distribution`,
                props: {
                  metricKey,
                  title: `${config.title} Distribution`,
                  subtitle: "Frequency distribution for the selected interval",
                },
              },
              {
                widgetId: "metric-insight-trend",
                key: `${metricKey}-trend`,
                props: {
                  metricKey,
                  title: `${config.title} Trend`,
                  subtitle: "Trend over the selected interval",
                  unit: config.unit,
                },
              },
            ]
          : [
              {
                widgetId: "metric-insight-trend",
                key: `${metricKey}-trend`,
                props: {
                  metricKey,
                  title: `${config.title} Trend`,
                  subtitle: "Trend over the selected interval",
                  unit: config.unit,
                },
              },
            ],
      },
    ],
  };
};
