import { useEffect, useMemo, useState } from "react";
import { Modal, Stack } from "@mantine/core";
import { addDays, startOfDay } from "date-fns";
import DashboardSections from "../Dashboard/DashboardSections";
import TimeIntervalStepper from "../TimeSelectorNav/TimeIntervalStepper";
import {
  buildAggregateInsightsComposition,
  useDashboardComposition,
} from "../../services/registry";
import { AggregateMetricKey } from "../../types/aggregate";
import {
  computeInterval,
  shiftAnchor,
} from "../TimeSelectorNav/TimeSelectorNav";
import { TimeInterval } from "../../types/timeInterval";

type AggregateInsightsModalViewProps = {
  metricKey: AggregateMetricKey;
  title: string;
  opened: boolean;
  onClose: () => void;
  initialInterval: TimeInterval;
};

const MAX_DATE_EXCLUSIVE = addDays(startOfDay(new Date()), 1);

export default function AggregateInsightsModalView({
  metricKey,
  title,
  opened,
  onClose,
  initialInterval,
}: AggregateInsightsModalViewProps) {
  const [timeInterval, setTimeInterval] =
    useState<TimeInterval>(initialInterval);

  useEffect(() => {
    setTimeInterval(initialInterval);
  }, [initialInterval]);

  const composition = useMemo(
    () => buildAggregateInsightsComposition(metricKey),
    [metricKey],
  );
  const sections = useDashboardComposition(composition, undefined, {
    timeInterval,
  });

  const canGoNext =
    computeInterval(
      timeInterval.granularity,
      shiftAnchor(timeInterval.granularity, timeInterval.anchorDate, 1),
      1,
    ).end <= MAX_DATE_EXCLUSIVE;

  const shiftInterval = (delta: number) => {
    if (delta > 0 && !canGoNext) return;

    const nextAnchor = shiftAnchor(
      timeInterval.granularity,
      timeInterval.anchorDate,
      delta,
    );
    setTimeInterval(computeInterval(timeInterval.granularity, nextAnchor, 1));
  };

  return (
    <Modal
      opened={opened}
      onClose={onClose}
      size="90%"
      centered
      withCloseButton={false}
      classNames={{
        content: "aggregate-insights-modalContent",
        body: "aggregate-insights-modalBody",
      }}
    >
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
            label={timeInterval.label}
            onPrevious={() => shiftInterval(-1)}
            onNext={() => shiftInterval(1)}
            disableNext={!canGoNext}
            className="aggregate-insights-stepper"
          />
        </div>

        <DashboardSections
          sections={sections.map((section) => ({
            ...section,
            className: `${section.className} aggregate-insights-grid`,
            slots: section.slots.map((slot) => ({
              key: slot.key,
              node: (
                <div className="aggregate-insights-cardWrap">{slot.node}</div>
              ),
            })),
          }))}
        />
      </Stack>
    </Modal>
  );
}
