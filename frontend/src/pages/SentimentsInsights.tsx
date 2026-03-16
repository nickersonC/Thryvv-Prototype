import React, { useMemo } from "react";
import AggregateStatsCard from "../components/Cards/AggregateStatsCard";
import TimeSelectorNav from "../components/TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../context/TimeInterval.context";
import {
  useTrackerLogRateQuery,
  useAvgWellnessQuery,
  useAvgEnergyQuery,
  useAvgSleepQuery,
} from "../services/queries/aggregate.query";

export default function SentimentsInsights() {
  const { setTimeInterval } = useTimeInterval();

  const { data: trackerData, isLoading: trackerLoading } = useTrackerLogRateQuery();
  const { data: wellnessData, isLoading: wellnessLoading } = useAvgWellnessQuery();
  const { data: energyData, isLoading: energyLoading } = useAvgEnergyQuery();
  const { data: sleepData, isLoading: sleepLoading } = useAvgSleepQuery();

  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    <div className="page-container">
      {/* Header */}
      <section className="page-title-section">
        <h2 className="page-title">Sentiments Insights</h2>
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
          title="Tracker Log Rate"
          value={trackerData?.value ?? null}
          change={trackerData?.change ?? null}
          loading={trackerLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Avg Overall Wellness"
          value={wellnessData?.value ?? null}
          change={wellnessData?.change ?? null}
          loading={wellnessLoading}
          unit="/100"
        />
        <AggregateStatsCard
          title="Avg Energy"
          value={energyData?.value ?? null}
          change={energyData?.change ?? null}
          loading={energyLoading}
          unit="/10"
        />
        <AggregateStatsCard
          title="Avg Sleep"
          value={sleepData?.value ?? null}
          change={sleepData?.change ?? null}
          loading={sleepLoading}
          unit="hrs"
        />
      </div>
    </div>
  );
}