import React, { useMemo } from "react";
import AggregateStatsCard from "../components/Cards/AggregateStatsCard";
import TimeSelectorNav from "../components/TimeSelectorNav/TimeSelectorNav";
import { useTimeInterval } from "../context/TimeInterval.context";
import {
  useCommunityVisitorsQuery,
  useCommunityEngagementQuery,
  useCommunityPostersQuery,
  useCommunityTotalPostsQuery,
} from "../services/queries/aggregate.query";

export default function CommunityInsights() {
  const { setTimeInterval } = useTimeInterval();

  const { data: visitorsData, isLoading: visitorsLoading } = useCommunityVisitorsQuery();
  const { data: comengagementData, isLoading: comengagementLoading } = useCommunityEngagementQuery();
  const { data: postersData, isLoading: postersLoading } = useCommunityPostersQuery();
  const { data: totalPostsData, isLoading: totalPostsLoading } = useCommunityTotalPostsQuery();

  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    <div className="page-container">
      {/* Header */}
      <section className="page-title-section">
        <h2 className="page-title">Community Insights</h2>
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
          title="Users Who Visit"
          value={visitorsData?.value ?? null}
          change={visitorsData?.change ?? null}
          loading={visitorsLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Users Who Engage"
          value={comengagementData?.value ?? null}
          change={comengagementData?.change ?? null}
          loading={comengagementLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Users Who Post"
          value={postersData?.value ?? null}
          change={postersData?.change ?? null}
          loading={postersLoading}
          unit="%"
        />
        <AggregateStatsCard
          title="Total Posts"
          value={totalPostsData?.value ?? null}
          change={totalPostsData?.change ?? null}
          loading={totalPostsLoading}
          unit=""
        />
      </div>
    </div>
  );
}