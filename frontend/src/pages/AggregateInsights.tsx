import { useMemo } from "react";
import { Navigate, useParams } from "react-router-dom";
import DashboardSkeleton from "../components/Dashboard/Dashboard";
import {
  buildAggregateInsightsComposition,
  useDashboardComposition,
} from "../services/registry";
import {
  METRIC_INSIGHT_CONFIGS,
  getMetricInsightConfig,
} from "../services/api/metricInsights.api";
import { AggregateMetricKey } from "../types/aggregate";

export default function AggregateInsights() {
  const { metricKey } = useParams<{ metricKey: string }>();

  if (!metricKey || !(metricKey in METRIC_INSIGHT_CONFIGS)) {
    return <Navigate to="/" replace />;
  }

  const typedMetricKey = metricKey as AggregateMetricKey;
  const config = getMetricInsightConfig(typedMetricKey);
  const composition = useMemo(
    () => buildAggregateInsightsComposition(typedMetricKey),
    [typedMetricKey],
  );
  const sections = useDashboardComposition(composition);

  return (
    <DashboardSkeleton title={`${config.title} Insights`} sections={sections} />
  );
}
