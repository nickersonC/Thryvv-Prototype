import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  LineChartCard,
  PieChartCard,
  TrendingKeywordCard,
} from "../components/Cards";
import { useCommunityDashboard } from "../services/hooks/useCommunityDashboard";

const CommunityInsights = () => {
  const {
    topicInterest, trendingKeywords,
  } = useCommunityDashboard();

  return (
    <DashboardSkeleton
      title="Community Insights"
      sections={[
        {
          key: "stats",
          className: "stats-grid",
          slots: [
            {
              key: "visit",
              node: <AggregateStatsCard 
              title="Visit Rate" />,
            },
            {
              key: "like-comment",
              node: <AggregateStatsCard 
              title="Like/Comment Rate" 
              />,
            },
            {
              key: "post",
              node: <AggregateStatsCard 
              title="Post Rate" 
              />,
            },
            {
              key: "total-post",
              node: <AggregateStatsCard 
              title="Total Posts" 

              />,
            },
          ],
        },
        {
          key: "charts",
          className: "charts-grid",
          slots: [
            {
              key: "community",
              node: <LineChartCard 
              title="Community Trends" 
              />,
            },
            {
              key: "total-posting",
              node: <LineChartCard 
              title="Total Posting Distribution" 
              />,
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
              key: "topic-interest",
              node: <PieChartCard 
              title="Topic Interest Snapshot" 
              data={topicInterest.data ?? []} 
              loading={topicInterest.isLoading} />,
            },
          ],
        },
      ]}
    />
  );
};


export default CommunityInsights;