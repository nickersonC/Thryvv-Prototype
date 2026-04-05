import AggregateInsightsModalView from "../components/AggregateInsights/AggregateInsightsModalView";
import { useTimeInterval } from "../context/TimeInterval.context";
import {
  METRIC_INSIGHT_CONFIGS,
  getMetricInsightConfig,
} from "../services/api/metricInsights.api";
import { AggregateMetricKey } from "../types/aggregate";
import { useInsightsPopup } from "../context/InsightsPopup.context";

type AggregateInsightsProps = {
  metricKey?: AggregateMetricKey | null;
  title?: string;
  opened?: boolean;
  onClose?: () => void;
};

export default function AggregateInsights({
  metricKey: metricKeyProp,
  title,
  opened,
  onClose,
}: AggregateInsightsProps = {}) {
  const { activeMetricKey, closeInsights } = useInsightsPopup();
  const { timeInterval } = useTimeInterval();

  const metricKey = metricKeyProp ?? activeMetricKey ?? null;
  const isOpen = opened ?? Boolean(metricKey);

  if (!metricKey || !(metricKey in METRIC_INSIGHT_CONFIGS)) {
    return null;
  }

  const typedMetricKey = metricKey as AggregateMetricKey;
  const resolvedTitle = title ?? getMetricInsightConfig(typedMetricKey).title;

  const handleClose = () => {
    onClose?.();
    closeInsights();
  };

  return (
    <AggregateInsightsModalView
      metricKey={typedMetricKey}
      title={resolvedTitle}
      opened={isOpen}
      onClose={handleClose}
      initialInterval={timeInterval}
    />
  );
}
