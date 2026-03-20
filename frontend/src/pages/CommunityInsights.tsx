import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  communityInsightsComposition,
  useDashboardComposition,
} from "../services/registry";

const CommunityInsights = () => {
  const sections = useDashboardComposition(communityInsightsComposition);

  return <DashboardSkeleton title="Community Insights" sections={sections} />;
};

export default CommunityInsights;
