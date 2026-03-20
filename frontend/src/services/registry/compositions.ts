import { DashboardComposition } from "../../types/widget";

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
        "engagement-stat",
        "mood-stat",
        "active-users-stat",
        "course-completion-stat",
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: ["participation-line-chart", "topic-interest-pie-chart"],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: ["trending-keywords", "burnout-risk-proportion"],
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
          widgetId: "total-steps-stat",
          key: "physical-total-steps",
        },
        {
          widgetId: "total-steps-stat",
          key: "physical-average-steps",
          props: { title: "Average Steps" },
        },
        {
          widgetId: "avg-wellness-stat",
          key: "physical-average-water",
          props: {
            title: "Average Water Intake",
          },
        },
      ],
    },
    {
      key: "charts",
      className: "full-width-grid",
      style: { gridAutoRows: "600px" },
      widgets: ["distribution"],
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
        "avg-wellness-stat",
        "avg-energy-stat",
        "avg-sleep-stat",
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: [
        {
          widgetId: "participation-line-chart",
          props: { title: "Sentiment Trends" },
        },
        {
          widgetId: "distribution",
          props: { title: "Sentiment Distribution" },
        },
      ],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: ["mood-proportion", "burnout-risk-proportion"],
    },
  ],
};

export const communityInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        "community-visitors-stat",
        "community-engagement-stat",
        "community-posters-stat",
        "community-total-posts-stat",
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: ["community-trends-line-chart", "total-posting-line-chart"],
    },
    {
      key: "bottom",
      className: "keyword-burnout-grid",
      widgets: ["trending-keywords", "topic-interest-pie-chart"],
    },
  ],
};

export const courseInsightsComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        "enrollment-rate-stat",
        {
          widgetId: "course-completion-stat",
          key: "course-completion-rate",
          props: { title: "Completion Rate" },
        },
        "avg-completion-time-stat",
        "best-course-stat",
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
        "course-rankings",
      ],
    },
    {
      key: "charts",
      className: "full-width-grid",
      style: { gridAutoRows: "600px" },
      widgets: ["course-completion-distribution"],
    },
  ],
};
