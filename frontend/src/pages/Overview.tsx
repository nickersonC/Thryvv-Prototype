import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  overviewComposition,
  useDashboardComposition,
} from "../services/registry";

const Overview = () => {
  const sections = useDashboardComposition(overviewComposition);

  return <DashboardSkeleton title="Welcome Alex" sections={sections} />;
};

export default Overview;
