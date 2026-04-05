import { AggregateMetricKey } from "../../../../types/aggregate";
import { histogramWidget, lineChartWidget } from "../factories";
import {
  fetchMetricDistributionInsight,
  fetchMetricTrendInsight,
} from "../../../api/metricInsights.api";

const resolveMetricKey = (instance: {
  props: Record<string, any>;
}): AggregateMetricKey => {
  return (instance.props.metricKey as AggregateMetricKey) ?? "engagement_score";
};

export const metricInsightDistributionWidget = histogramWidget(
  "metric-insight-distribution",
  "Distribution",
  ["metricInsightDistribution"],
  (timeInterval, context) =>
    fetchMetricDistributionInsight(
      timeInterval,
      resolveMetricKey(context.instance),
    ),
  {
    subtitle: "Frequency distribution for the selected interval",
  },
);

export const metricInsightTrendWidget = lineChartWidget(
  "metric-insight-trend",
  "Trend",
  ["metricInsightTrend"],
  (timeInterval, context) =>
    fetchMetricTrendInsight(timeInterval, resolveMetricKey(context.instance)),
  {
    subtitle: "Trend over the selected interval",
  },
);
