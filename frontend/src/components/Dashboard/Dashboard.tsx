import React from "react";
import TimeSelectorNav from "../TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { Granularity, TimeInterval } from "../../types/timeInterval";
import { DashboardSection } from "../../types/dashboardLayout";

const DEFAULT_MIN_SELECTABLE_DATE = new Date(2016, 0, 1);

export interface DashboardSkeletonProps {
  title?: string;
  sections?: DashboardSection[];
  minSelectableDate?: Date;
  maxSelectableDate?: Date;
  initialGranularity?: Granularity;
  weekStartsOn?: 0 | 1;
  onIntervalChange?: (interval: TimeInterval) => void;
}

// ─── Component ────────────────────────────────────────────────────────────────

const DashboardSkeleton = ({
  title = "Welcome",
  sections = [],
  minSelectableDate,
  maxSelectableDate,
  initialGranularity = "month",
  weekStartsOn = 1,
  onIntervalChange,
}: DashboardSkeletonProps) => {
  const { setTimeInterval } = useTimeInterval();

  const handleIntervalChange = (interval: TimeInterval) => {
    setTimeInterval(interval);
    onIntervalChange?.(interval);
  };

  return (
    <div className="page-container">
      {/* ── Header ──────────────────────────────────────────────────────────── */}
      <section className="page-title-section">
        <h2 className="page-title">{title}</h2>
        <div className="view-filters">
          <TimeSelectorNav
            startDate={minSelectableDate ?? DEFAULT_MIN_SELECTABLE_DATE}
            endDate={maxSelectableDate ?? new Date()}
            initialGranularity={initialGranularity}
            weekStartsOn={weekStartsOn}
            onIntervalChange={handleIntervalChange}
          />
        </div>
      </section>

      {/* ── Sections (fully freeform) ────────────────────────────────────────── */}
      {sections.map(({ key, className, slots, style }) =>
        slots.length > 0 ? (
          <div key={key} className={className} style={style}>
            {slots.map(({ key: slotKey, node }) => (
              <React.Fragment key={slotKey}>{node}</React.Fragment>
            ))}
          </div>
        ) : null,
      )}
    </div>
  );
};

export default DashboardSkeleton;
