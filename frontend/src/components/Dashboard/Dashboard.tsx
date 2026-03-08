import React, { useMemo } from "react";
import AggregateStatsCard from "../Cards/AggregateStatsCard";
import TimeSelectorNav from "../TimeSelectorNav/TimeSelectorNav";
import PieChartCard from "../Cards/PieChartCard";
import TrendingKeywordCard from "../Cards/TrendingKeywordCard";
import BurnoutRiskCard from "../Cards/BurnoutRiskCard";
import LineChartCard from "../Cards/LineChartCard";
import { useTimeInterval } from "../../context/TimeInterval.context";
import {
  useCourseCompletionQuery,
  useEngagementQuery,
  useMoodQuery,
  useStepsQuery,
} from "../../services/queries/aggregate.query";

interface DashboardProps {
  title?: string;
  filters?: string[];
}

const Dashboard = ({
  title = "Welcome Alex",
  filters = ["All", "Today", "Week", "Month"],
}: DashboardProps) => {
  const { setTimeInterval } = useTimeInterval();
  const { data: engagementData, isLoading: engagementLoading } =
    useEngagementQuery();
  const { data: moodData, isLoading: moodLoading } = useMoodQuery();
  const { data: stepsData, isLoading: stepsLoading } = useStepsQuery();
  const { data: courseCompletionData, isLoading: courseCompletionLoading } =
    useCourseCompletionQuery();

  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    <div className="page-container">
      {/* Welcome Section */}
      <section className="page-title-section">
        <h2 className="page-title">{title}</h2>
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
          title="Engagement Rate"
          value={engagementData?.value ?? null}
          change={engagementData?.change ?? null}
          loading={engagementLoading}
        />
        <AggregateStatsCard
          title="Mood"
          value={moodData?.value ?? null}
          change={moodData?.change ?? null}
          loading={moodLoading}
        />
        <AggregateStatsCard
          title="Steps"
          value={stepsData?.value ?? null}
          change={stepsData?.change ?? null}
          loading={stepsLoading}
        />
        <AggregateStatsCard
          title="Course Completion"
          value={courseCompletionData?.value ?? null}
          change={courseCompletionData?.change ?? null}
          loading={courseCompletionLoading}
        />
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        <LineChartCard title="Participation Trends" />
        <PieChartCard title="Topic Interest Snapshot" />
      </div>

      {/* Keywords Section */}
      <div className="keyword-burnout-grid">
        <div className="keywords-section">
          <TrendingKeywordCard title="Trending Keywords" />
        </div>
        <div className="burnout-section">
          <BurnoutRiskCard title="Burnout Risk" />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
