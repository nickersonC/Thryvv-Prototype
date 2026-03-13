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
  useActiveUsersQuery,
} from "../../services/queries/aggregate.query";
import { useTopicInterestQuery } from "../../services/queries/piechart.query";
import { useTrendingKeywordQuery } from "../../services/queries/trendingKeyword.query";
import { useParticipationTrendsQuery } from "../../services/queries/participationTrends.query";
import { useBurnoutRiskQuery } from "../../services/queries/burnoutRisk.query";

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
  const { data: activeUsersData, isLoading: activeUsersLoading } = useActiveUsersQuery();
  const { data: courseCompletionData, isLoading: courseCompletionLoading } =
    useCourseCompletionQuery();
  const { data: topicInterestData, isLoading: topicInterestLoading } =
    useTopicInterestQuery();
  const { data: trendingKeywordsData, isLoading: trendingKeywordsLoading } =
    useTrendingKeywordQuery();
  const { data: participationData, isLoading: participationLoading } =
    useParticipationTrendsQuery();
  const { data: burnoutRiskData, isLoading: burnoutRiskLoading } =
    useBurnoutRiskQuery();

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
          title="Overall Mood"
          value={moodData?.value ?? null}
          change={moodData?.change ?? null}
          loading={moodLoading}
          unit="/10"
          icon={"heart"}
          iconBgColour="#E65889"
        />
        <AggregateStatsCard
          title="Active Users"
          value={activeUsersData?.value ?? null}
          change={activeUsersData?.change ?? null}
          loading={activeUsersLoading}
          unit="%"
          iconBgColour="#8A86E1"
        />
        <AggregateStatsCard
          title="Course Completion"
          value={courseCompletionData?.value ?? null}
          change={courseCompletionData?.change ?? null}
          loading={courseCompletionLoading}
          icon={"book"}
        />
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        <LineChartCard
          title="Participation Trends"
          chartData={participationData?.chartData ?? []}
          segments={participationData?.segments ?? []}
          alertText={participationData?.alertText}
          loading={participationLoading}
        />
        <PieChartCard
          title="Topic Interest Snapshot"
          data={topicInterestData ?? []}
          loading={topicInterestLoading}
        />
      </div>

      {/* Keywords Section */}
      <div className="keyword-burnout-grid">
        <div className="keywords-section">
          <TrendingKeywordCard
            title="Trending Keywords"
            keywords={trendingKeywordsData ?? []}
            loading={trendingKeywordsLoading}
          />
        </div>
        <div className="burnout-section">
          <BurnoutRiskCard
            title="Burnout Risk"
            chartData={burnoutRiskData?.chartData ?? []}
            segments={burnoutRiskData?.segments ?? []}
            alertText={burnoutRiskData?.alertText}
            loading={burnoutRiskLoading}
          />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
