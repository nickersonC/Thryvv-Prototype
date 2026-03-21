import React, { useMemo } from "react";
import AggregateStatsCard from "../components/Cards/AggregateStatsCard";
import TimeSelectorNav from "../components/TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../context/TimeInterval.context";
import {
  useStepsLogRateQuery,
  useTotalStepsQuery,
  useAvgStepsQuery,
  useAvgCaloriesQuery,
} from "../services/queries/aggregate.query";

export default function TrackerInsights() {
  const { setTimeInterval } = useTimeInterval();

  const { data: stepsLogRateData, isLoading: stepsLogRateLoading } = useStepsLogRateQuery();
  const { data: totalStepsData, isLoading: totalStepsLoading } = useTotalStepsQuery();
  const { data: avgStepsData, isLoading: avgStepsLoading } = useAvgStepsQuery();
  const { data: avgCaloriesData, isLoading: avgCaloriesLoading } = useAvgCaloriesQuery();

  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    <div className="page-container">
      {/* Header */}
      <section className="page-title-section">
        <h2 className="page-title">Tracker Insights</h2>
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

      {/* Stats Grid */}
      <div className="stats-grid">
        <AggregateStatsCard
          title="Users Who Log Steps"
          value={stepsLogRateData?.value ?? null}
          change={stepsLogRateData?.change ?? null}
          loading={stepsLogRateLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Total Steps"
          value={totalStepsData?.value ?? null}
          change={totalStepsData?.change ?? null}
          loading={totalStepsLoading}
          unit=""
        />
        <AggregateStatsCard
          title="Avg Steps"
          value={avgStepsData?.value ?? null}
          change={avgStepsData?.change ?? null}
          loading={avgStepsLoading}
          unit=""
        />
        <AggregateStatsCard
          title="Avg Calories Burned"
          value={avgCaloriesData?.value ?? null}
          change={avgCaloriesData?.change ?? null}
          loading={avgCaloriesLoading}
          unit=" kcal"
        />
      </div>
    </div>
  );
}