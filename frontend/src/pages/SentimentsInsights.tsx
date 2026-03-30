import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  sentimentInsightsComposition,
  useDashboardComposition,
} from "../services/registry";

const SentimentInsights = () => {
  const sections = useDashboardComposition(sentimentInsightsComposition);

  return <DashboardSkeleton title="Sentiment Insights" sections={sections} />;
};

export default SentimentInsights;
