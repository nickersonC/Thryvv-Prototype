import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  LineChartCard,
  PieChartCard,
  TrendingKeywordCard,
  BurnoutRiskCard,
} from "../components/Cards";
import { useOverviewDashboard } from "../services/hooks/useOverviewDashboard";

const Overview = () => {
  const {
    engagement, mood, activeUsers, courseCompletion,
    topicInterest, trendingKeywords, participation, burnoutRisk,
  } = useOverviewDashboard();

  return (
    <DashboardSkeleton
      title="Welcome Alex"
      sections={[
        {
          key: "stats",
          className: "stats-grid",
          slots: [
            {
              key: "engagement",
              node: <AggregateStatsCard 
              title="Engagement Rate" 
              value={engagement.data?.value ?? null} 
              change={engagement.data?.change ?? null} 
              loading={engagement.isLoading} />,
            },
            {
              key: "mood",
              node: <AggregateStatsCard 
              title="Overall Mood" 
              value={mood.data?.value ?? null} 
              change={mood.data?.change ?? null} 
              loading={mood.isLoading} unit="/10" />,
            },
            {
              key: "active-users",
              node: <AggregateStatsCard 
              title="Active Users" 
              value={activeUsers.data?.value ?? null} 
              change={activeUsers.data?.change ?? null} 
              loading={activeUsers.isLoading} unit="%" />,
            },
            {
              key: "course-completion",
              node: <AggregateStatsCard 
              title="Course Completion" 
              value={courseCompletion.data?.value ?? null} 
              change={courseCompletion.data?.change ?? null} 
              loading={courseCompletion.isLoading} />,
            },
          ],
        },
        {
          key: "charts",
          className: "charts-grid",
          slots: [
            {
              key: "participation",
              node: <LineChartCard 
              title="Participation Trends" 
              chartData={participation.data?.chartData ?? []} 
              segments={participation.data?.segments ?? []} 
              alertText={participation.data?.alertText} 
              loading={participation.isLoading} />,
            },
            {
              key: "topic-interest",
              node: <PieChartCard 
              title="Topic Interest Snapshot" 
              data={topicInterest.data ?? []} 
              loading={topicInterest.isLoading} />,
            },
          ],
        },
        {
          key: "bottom",
          className: "keyword-burnout-grid",
          slots: [
            {
              key: "keywords",
              node: <TrendingKeywordCard 
              title="Trending Keywords" 
              keywords={trendingKeywords.data ?? []} 
              loading={trendingKeywords.isLoading} />,
            },
            {
              key: "burnout",
              node: <BurnoutRiskCard 
              title="Burnout Risk" 
              chartData={burnoutRisk.data?.chartData ?? []} 
              segments={burnoutRisk.data?.segments ?? []} 
              alertText={burnoutRisk.data?.alertText} 
              loading={burnoutRisk.isLoading} />,
            },
          ],
        },
      ]}
    />
  );
};


export default Overview;