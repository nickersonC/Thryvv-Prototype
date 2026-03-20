import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  courseInsightsComposition,
  useDashboardComposition,
} from "../services/registry";

const CoursesManagement = () => {
  const sections = useDashboardComposition(courseInsightsComposition);

  return <DashboardSkeleton title="Course Insights" sections={sections} />;
};

export default CoursesManagement;
