import { useEffect, useMemo, useState } from "react";
import { Modal, Stack } from "@mantine/core";
import { addDays, startOfDay } from "date-fns";
import DashboardSections from "../Dashboard/DashboardSections";
import TimeIntervalStepper from "../TimeSelectorNav/TimeIntervalStepper";
import {
  fetchAIInsights,
  type AIInsightsResponse,
} from "../../services/api/aiInsights.api";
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

const toISODate = (date: Date) => date.toISOString().split("T")[0];

const getInclusiveEndDate = (timeInterval: TimeInterval) => {
  const inclusiveEnd = new Date(timeInterval.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);
  return inclusiveEnd;
};

export default function AggregateInsightsModalView({
  metricKey,
  title,
  opened,
  onClose,
  initialInterval,
}: AggregateInsightsModalViewProps) {
  const [timeInterval, setTimeInterval] =
    useState<TimeInterval>(initialInterval);
  const [lesegoInsight, setLesegoInsight] =
    useState<AIInsightsResponse | null>(null);
  const [lesegoLoading, setLesegoLoading] = useState(false);
  const [lesegoError, setLesegoError] = useState<string | null>(null);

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

  const topRecommendations = useMemo(() => {
    if (!lesegoInsight?.sections?.length) return [];

    const seen = new Set<string>();
    return lesegoInsight.sections
      .flatMap((section) => section.recommendations)
      .filter((item) => {
        if (seen.has(item)) return false;
        seen.add(item);
        return true;
      })
      .slice(0, 3);
  }, [lesegoInsight]);

  useEffect(() => {
    if (!opened || !metricKey) {
      setLesegoInsight(null);
      setLesegoError(null);
      setLesegoLoading(false);
      return;
    }

    let cancelled = false;

    const loadLesegoInsight = async () => {
      setLesegoLoading(true);
      setLesegoError(null);

      try {
        const result = await fetchAIInsights({
          promptType: "freeform",
          userMessage:
            `You are Lesego, a 360° wellness companion. ` +
            `The user is viewing the ${title} insight layer for ${timeInterval.label}. ` +
            `Give a concise snapshot of the ${title} data, explain what it means, ` +
            `and tell the user how to proceed next. Keep it specific, practical, and brief.`,
          startDate: toISODate(timeInterval.start),
          endDate: toISODate(getInclusiveEndDate(timeInterval)),
          metricKey,
        });

        if (!cancelled) {
          setLesegoInsight(result);
        }
      } catch (err: unknown) {
        if (!cancelled) {
          setLesegoError(
            err instanceof Error ? err.message : "Failed to load Lesego insights.",
          );
        }
      } finally {
        if (!cancelled) {
          setLesegoLoading(false);
        }
      }
    };

    void loadLesegoInsight();

    return () => {
      cancelled = true;
    };
  }, [opened, metricKey, timeInterval, title]);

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

        <article className="aggregate-lesego-card">
          <div className="aggregate-lesego-header">
            <div>
              <p className="aggregate-lesego-eyebrow">Lesego</p>
              <h3 className="aggregate-lesego-title">AI snapshot</h3>
            </div>
            <span className="aggregate-lesego-pill">Gemini powered</span>
          </div>

          {lesegoLoading ? (
            <div className="aggregate-lesego-loading">
              <div className="ai-insights__spinner" />
              <p className="ai-insights__loading-text">
                Lesego is preparing your snapshot...
              </p>
            </div>
          ) : lesegoError ? (
            <div className="aggregate-lesego-error">{lesegoError}</div>
          ) : lesegoInsight ? (
            <>
              <p className="aggregate-lesego-text">{lesegoInsight.text}</p>
              <div className="ai-insights__summary">{lesegoInsight.summary}</div>

              {topRecommendations.length > 0 && (
                <>
                  <p className="ai-insights__label">How to proceed</p>
                  <ul className="ai-insights__list ai-insights__list--recs">
                    {topRecommendations.map((item, index) => (
                      <li key={`${item}-${index}`}>{item}</li>
                    ))}
                  </ul>
                </>
              )}
            </>
          ) : null}
        </article>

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
