import React, { useMemo } from "react";
import TimeSelectorNav from "../TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { Granularity, TimeInterval } from "../../types/timeInterval";

// ─── Types ────────────────────────────────────────────────────────────────────

/** A single card within a section */
export interface DashboardSlot {
  key: string;
  node: React.ReactNode;
}

/**
 * A layout region on the dashboard.
 *
 * - `key`       — unique id for the section
 * - `className` — CSS grid class controlling how cards are arranged
 * - `slots`     — cards rendered inside this region
 *
 * Common className values (add more in your CSS as needed):
 *   "stats-grid"             4-column stat cards
 *   "charts-grid"            2-column charts
 *   "keyword-burnout-grid"   2-column bottom row
 *   "full-width-grid"        single full-width card
 */
export interface DashboardSection {
  key: string;
  className: string;
  slots: DashboardSlot[];
  style?: React.CSSProperties;
}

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

  const defaultMin = useMemo(() => new Date(2016, 0, 1), []);
  const defaultMax = useMemo(() => new Date(), []);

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
            startDate={minSelectableDate ?? defaultMin}
            endDate={maxSelectableDate ?? defaultMax}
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
