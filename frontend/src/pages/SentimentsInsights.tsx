import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  TrendLineChartCard,
  BurnoutRiskCard,
  DistributionCard,
} from "../components/Cards";
import { useSentimentDashboard } from "../services/hooks/useSentimentDashboard";
import { SeriesConfig } from "../types/trendLineChart";

const SENTIMENT_SERIES: SeriesConfig[] = [
  { key: "energy",       label: "Energy Level",   color: "#79E0C8" },
  { key: "sleepQuality", label: "Sleep Quality",   color: "#8A86E1" },
  { key: "wellness",     label: "Wellness Score",  color: "#E65889" },
];

const SentimentInsights = () => {
  const {
    burnoutRisk,
    sentimentTrends,
    distribution 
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
              node: <TrendLineChartCard
                title="Sentiment Trends"
                subtitle="Energy, sleep & wellness over time"
                series={SENTIMENT_SERIES}
                chartData={sentimentTrends.data?.chartData ?? []}
                segments={sentimentTrends.data?.segments ?? []}
                alertText={sentimentTrends.data?.alertText}
                loading={sentimentTrends.isLoading}
              />,
            },
            {
              key: "sentiment-distribution",
              node: (
                <DistributionCard
                  title="Sentiment Distribution"
                  metrics={distribution.data ?? []}
                  loading={distribution.isLoading}
                />
              ),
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
