import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  LineChartCard,
  PieChartCard,
  TrendingKeywordCard,
  BurnoutRiskCard,
  DistributionCard,
} from "../components/Cards";
import { useSentimentDashboard } from "../services/hooks/useSentimentDashboard";

const SentimentInsights = () => {
  const {
    burnoutRisk,
    distribution,
  } = useSentimentDashboard();

  return (
    <DashboardSkeleton
      title="Sentiment Insights"
      sections={[
        {
          key: "stats",
          className: "stats-grid",
          slots: [
            {
              key: "engagement",
              node: <AggregateStatsCard 
              title="Log Rate" 
              />,
            },
            {
              key: "wellness",
              node: <AggregateStatsCard 
              title="Average Wellness Level" 
              />,
            },
            {
              key: "energy",
              node: <AggregateStatsCard 
              title="Average Energy Level" 
              />,
            },
            {
              key: "sleep",
              node: <AggregateStatsCard 
              title="Average Sleep Quality" 
              />,
            },
          ],
        },
        {
          key: "charts",
          className: "charts-grid",
          slots: [
            {
              key: "sentiment-trends",
              node: <LineChartCard title="Sentiment Trends" />,
            },
            {
              key: "sentiment-distribution",
              node: <DistributionCard 
              title="Sentiment Distribution" 
              metrics={distribution.data ?? []}
              loading={distribution.isLoading} />,
            },
          ],
        },
        {
          key: "bottom",
          className: "keyword-burnout-grid",
          slots: [
            {
              key: "mood",
              node: <BurnoutRiskCard title="Mood Proportion" 
              />,
            },
            {
              key: "burnout",
              node: <BurnoutRiskCard title="Burnout Risk" 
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

export default SentimentInsights;