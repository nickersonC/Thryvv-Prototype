import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  physicalInsightsComposition,
  useDashboardComposition,
} from "../services/registry";

const x = {
  a: 1,
  a: 2,
}
const PhysicalInsights = () => {
  const sections = useDashboardComposition(physicalInsightsComposition);

  return <DashboardSkeleton title="Physical Insights" sections={sections} />;
};

export default PhysicalInsights;
