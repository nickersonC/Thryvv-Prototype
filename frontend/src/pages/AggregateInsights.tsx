import { useMemo } from "react";
import { Modal, Stack } from "@mantine/core";
import { addDays, startOfDay } from "date-fns";
import { useNavigate, useParams } from "react-router-dom";
import TimeIntervalStepper from "../components/TimeSelectorNav/TimeIntervalStepper";
import {
  TimeIntervalProvider,
  useTimeInterval,
} from "../context/TimeInterval.context";
import {
  buildAggregateInsightsComposition,
  useDashboardComposition,
} from "../services/registry";
import {
  METRIC_INSIGHT_CONFIGS,
  getMetricInsightConfig,
} from "../services/api/metricInsights.api";
import { AggregateMetricKey } from "../types/aggregate";
import {
  computeInterval,
  shiftAnchor,
} from "../components/TimeSelectorNav/TimeSelectorNav";
import { useInsightsPopup } from "../context/InsightsPopup.context";

type AggregateInsightsProps = {
  metricKey?: AggregateMetricKey | null;
  title?: string;
  opened?: boolean;
  onClose?: () => void;
};

type AggregateInsightsModalProps = {
  metricKey: AggregateMetricKey;
  title?: string;
  opened?: boolean;
  onClose?: () => void;
  shouldNavigateBack?: boolean;
};

function AggregateInsightsModal({
  metricKey,
  title,
  opened = true,
  onClose,
  shouldNavigateBack = false,
}: AggregateInsightsModalProps) {
  const navigate = useNavigate();
  const { closeInsights } = useInsightsPopup();
  const { timeInterval: parentInterval } = useTimeInterval();
  const config = getMetricInsightConfig(metricKey);

  const closePopup = () => {
    onClose?.();
    closeInsights();
    if (shouldNavigateBack) {
      navigate(-1);
    }
  };

  return (
    <Modal
      opened={opened}
      onClose={closePopup}
      size="90%"
      centered
      withCloseButton={false}
      classNames={{
        content: "aggregate-insights-modalContent",
        body: "aggregate-insights-modalBody",
      }}
    >
      <TimeIntervalProvider initialTimeInterval={parentInterval}>
        <AggregateInsightsBody
          metricKey={metricKey}
          title={title ?? config.title}
          onClose={closePopup}
        />
      </TimeIntervalProvider>
    </Modal>
  );
}

function AggregateInsightsBody({
  metricKey,
  title,
  onClose,
}: {
  metricKey: AggregateMetricKey;
  title: string;
  onClose: () => void;
}) {
  const { timeInterval, setTimeInterval } = useTimeInterval();

  const config = getMetricInsightConfig(metricKey);
  const composition = useMemo(
    () => buildAggregateInsightsComposition(metricKey),
    [metricKey],
  );
  const sections = useDashboardComposition(composition);

  const currentInterval = timeInterval;
  const maxDateExclusive = addDays(startOfDay(new Date()), 1);
  const canGoNext =
    computeInterval(
      currentInterval.granularity,
      shiftAnchor(currentInterval.granularity, currentInterval.anchorDate, 1),
      1,
    ).end <= maxDateExclusive;

  const handlePrevious = () => {
    const nextAnchor = shiftAnchor(
      currentInterval.granularity,
      currentInterval.anchorDate,
      -1,
    );
    setTimeInterval(
      computeInterval(currentInterval.granularity, nextAnchor, 1),
    );
  };

  const handleNext = () => {
    if (!canGoNext) return;
    const nextAnchor = shiftAnchor(
      currentInterval.granularity,
      currentInterval.anchorDate,
      1,
    );
    setTimeInterval(
      computeInterval(currentInterval.granularity, nextAnchor, 1),
    );
  };

  return (
    <Stack gap="md" className="aggregate-insights-shell">
      <div className="aggregate-insights-headerRow">
        <h2 className="aggregate-insights-title">{title} Insights</h2>

        <button
          type="button"
          className="aggregate-insights-closeBtn"
          aria-label="Close insights popup"
          onClick={onClose}
        >
          ×
        </button>

        <TimeIntervalStepper
          label={currentInterval.label}
          onPrevious={handlePrevious}
          onNext={handleNext}
          disableNext={!canGoNext}
          className="aggregate-insights-stepper"
        />
      </div>

      {sections.map(({ key, className, slots, style }) =>
        slots.length > 0 ? (
          <div
            key={key}
            className={`${className} aggregate-insights-grid`}
            style={style}
          >
            {slots.map(({ key: slotKey, node }) => (
              <div key={slotKey} className="aggregate-insights-cardWrap">
                {node}
              </div>
            ))}
          </div>
        ) : null,
      )}
    </Stack>
  );
}

export default function AggregateInsights({
  metricKey: metricKeyProp,
  title,
  opened,
  onClose,
}: AggregateInsightsProps = {}) {
  const routeParams = useParams<{ metricKey: string }>();
  const { activeMetricKey, closeInsights } = useInsightsPopup();

  const metricKeyFromRoute = routeParams.metricKey as
    | AggregateMetricKey
    | undefined;
  const metricKey =
    metricKeyProp ?? activeMetricKey ?? metricKeyFromRoute ?? null;
  const isOpen = opened ?? Boolean(metricKey);

  if (!metricKey || !(metricKey in METRIC_INSIGHT_CONFIGS)) {
    return null;
  }

  const typedMetricKey = metricKey as AggregateMetricKey;
  return (
    <AggregateInsightsModal
      metricKey={typedMetricKey}
      title={title}
      opened={isOpen}
      onClose={onClose ?? closeInsights}
      shouldNavigateBack={Boolean(metricKeyFromRoute)}
    />
  );
}
