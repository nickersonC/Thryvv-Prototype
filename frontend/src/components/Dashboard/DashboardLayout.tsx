import React from "react";
import TimeSelectorNav from "../TimeSelectorNav/TimeSelectorNav";
import AggregateStatsCard from "../AggregateStatsCard/AggregateStatsCard";
import { useMoodQuery } from "../../services/queries/aggregate.query";
import { useTimeInterval } from "../../context/TimeInterval.context";

const DashboardLayout = () => {
  const { setTimeInterval } = useTimeInterval();
  const { data: moodData, isLoading: moodLoading } = useMoodQuery();
  const moodScore = moodData?.value ?? null;

  return (
    <div>
      <div>
        <TimeSelectorNav
          startDate={new Date(2016, 0, 1)}
          endDate={new Date()}
          onIntervalChange={setTimeInterval}
        />
        <AggregateStatsCard
          title="Mood Score"
          value={moodScore}
          loading={moodLoading}
        />
      </div>
    </div>
  );
};

export default DashboardLayout;
