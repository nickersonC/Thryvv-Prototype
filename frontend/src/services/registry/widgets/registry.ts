import { WidgetDefinition, WidgetId } from "../../../types/widget";
import * as widgetDefinitions from "./definitions";

/**
 * Global widget registry
 * Maps widget IDs to their definitions for lookup and composition
 */
export const widgetRegistry: Record<WidgetId, WidgetDefinition> = {
  "engagement-stat": widgetDefinitions.engagementStatWidget,
  "mood-stat": widgetDefinitions.moodStatWidget,
  "active-users-stat": widgetDefinitions.activeUsersStatWidget,
  "course-completion-stat": widgetDefinitions.courseCompletionStatWidget,
  "tracker-log-rate-stat": widgetDefinitions.trackerLogRateStatWidget,
  "total-steps-stat": widgetDefinitions.totalStepsStatWidget,
  "avg-wellness-stat": widgetDefinitions.avgWellnessStatWidget,
  "avg-energy-stat": widgetDefinitions.avgEnergyStatWidget,
  "avg-sleep-stat": widgetDefinitions.avgSleepStatWidget,
  "community-visitors-stat": widgetDefinitions.communityVisitorsStatWidget,
  "community-engagement-stat": widgetDefinitions.communityEngagementStatWidget,
  "community-posters-stat": widgetDefinitions.communityPostersStatWidget,
  "community-total-posts-stat": widgetDefinitions.communityTotalPostsStatWidget,
  "enrollment-rate-stat": widgetDefinitions.enrollmentRateStatWidget,
  "avg-completion-time-stat": widgetDefinitions.avgCompletionTimeStatWidget,
  "best-course-stat": widgetDefinitions.bestCourseStatWidget,
  "avg-steps-stat": widgetDefinitions.avgStepsStatWidget,
  "steps-log-rate-stat": widgetDefinitions.stepsLogRateStatWidget,
  "avg-calories-stat": widgetDefinitions.avgCaloriesStatWidget,
  "avg-water-intake-stat": widgetDefinitions.avgWaterIntakeStatWidget,
  "course-enrollment-rate-stat":
    widgetDefinitions.courseEnrollmentRateStatWidget,
  "avg-course-progress-stat": widgetDefinitions.avgCourseProgressStatWidget,
  "avg-course-completion-days-stat":
    widgetDefinitions.avgCourseCompletionDaysStatWidget,
  "bps-score-stat": widgetDefinitions.bpsScoreStatWidget,
  "participation-line-chart": widgetDefinitions.participationLineChartWidget,
  "sentiment-trends-line-chart":
    widgetDefinitions.sentimentTrendsLineChartWidget,
  "community-trends-line-chart":
    widgetDefinitions.communityTrendsLineChartWidget,
  "total-posting-line-chart": widgetDefinitions.totalPostingLineChartWidget,
  "topic-interest-pie-chart": widgetDefinitions.topicInterestPieChartWidget,
  "trending-keywords": widgetDefinitions.trendingKeywordsWidget,
  "course-rankings": widgetDefinitions.courseRankingsWidget,
  "burnout-risk-proportion": widgetDefinitions.burnoutRiskProportionWidget,
  "mood-proportion": widgetDefinitions.moodProportionWidget,
  "course-completion-distribution":
    widgetDefinitions.courseCompletionDistributionWidget,
  "physical-distribution": widgetDefinitions.physicalDistributionWidget,
  "sentiment-distribution": widgetDefinitions.sentimentDistributionWidget,
  "metric-insight-distribution":
    widgetDefinitions.metricInsightDistributionWidget,
  "metric-insight-trend": widgetDefinitions.metricInsightTrendWidget,
};

/**
 * Resolves a widget ID to its definition, or throws if not found
 */
export const getWidget = (widgetId: WidgetId): WidgetDefinition => {
  const widget = widgetRegistry[widgetId];
  if (!widget) {
    throw new Error(
      `Widget "${widgetId}" not found in registry. Available: ${Object.keys(widgetRegistry).join(", ")}`,
    );
  }
  return widget;
};
