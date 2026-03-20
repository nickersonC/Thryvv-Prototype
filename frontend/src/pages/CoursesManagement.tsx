import React, { useMemo } from "react";
import AggregateStatsCard from "../components/Cards/AggregateStatsCard";
import TimeSelectorNav from "../components/TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../context/TimeInterval.context";
import {
  useCourseEnrollmentRateQuery,
  useCourseCompletionQuery,
  useAvgCourseCompletionDaysQuery,
  useAvgCourseProgressQuery,
} from "../services/queries/aggregate.query";

export default function CoursesManagement() {
  const { setTimeInterval } = useTimeInterval();

  const { data: enrollmentRateData, isLoading: enrollmentRateLoading } = useCourseEnrollmentRateQuery();
  const { data: completionRateData, isLoading: completionRateLoading } = useCourseCompletionQuery();
  const { data: avgCompletionDaysData, isLoading: avgCompletionDaysLoading } = useAvgCourseCompletionDaysQuery();
  const { data: avgProgressData, isLoading: avgProgressLoading } = useAvgCourseProgressQuery();

  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    <div className="page-container">
      <section className="page-title-section">
        <h2 className="page-title">Courses Management</h2>
        <div className="view-filters">
          <TimeSelectorNav
            startDate={minSelectableDate}
            endDate={maxSelectableDate}
            initialGranularity="month"
            weekStartsOn={1}
            onIntervalChange={setTimeInterval}
          />
        </div>
      </section>

      <div className="stats-grid">
        <AggregateStatsCard
          title="Enrollment Rate"
          value={enrollmentRateData?.value ?? null}
          change={enrollmentRateData?.change ?? null}
          loading={enrollmentRateLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Completion Rate"
          value={completionRateData?.value ?? null}
          change={completionRateData?.change ?? null}
          loading={completionRateLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Avg Completion Time"
          value={avgCompletionDaysData?.value ?? null}
          change={avgCompletionDaysData?.change ?? null}
          loading={avgCompletionDaysLoading}
          unit=" days"
        />
        <AggregateStatsCard
          title="Avg Course Progress"
          value={avgProgressData?.value ?? null}
          change={avgProgressData?.change ?? null}
          loading={avgProgressLoading}
          unit="%"
        />
      </div>
    </div>
  );
}