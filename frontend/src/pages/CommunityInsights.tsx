import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  TrendLineChartCard,
  PieChartCard,
  TrendingKeywordCard,
} from "../components/Cards";
import { useCommunityDashboard } from "../services/hooks/useCommunityDashboard";
import { SeriesConfig } from "../types/trendLineChart";

const COMMUNITY_SERIES: SeriesConfig[] = [
  { key: "views",         label: "Views",             color: "#79E0C8" },
  { key: "commentsLikes", label: "Comments / Likes",  color: "#8A86E1" },
  { key: "posts",         label: "Posts",              color: "#E65889" },
];

const CommunityInsights = () => {
  const {
    topicInterest, trendingKeywords, communityTrends,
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
              node: <TrendLineChartCard
                title="Community Trends"
                subtitle="Views, engagement & posts over time"
                series={COMMUNITY_SERIES}
                chartData={communityTrends.data?.chartData ?? []}
                segments={communityTrends.data?.segments ?? []}
                alertText={communityTrends.data?.alertText}
                loading={communityTrends.isLoading}
              />,
            },
            {
              key: "total-posting",
              node: <TrendLineChartCard
                title="Total Posting Distribution"
                subtitle="Post volume trends"
                series={COMMUNITY_SERIES}
                chartData={communityTrends.data?.chartData ?? []}
                segments={communityTrends.data?.segments ?? []}
                alertText={communityTrends.data?.alertText}
                loading={communityTrends.isLoading}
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
