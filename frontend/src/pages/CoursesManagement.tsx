import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  TrendingKeywordCard,
  BurnoutRiskCard,
} from "../components/Cards";
import { useCourseDashboard } from "../services/hooks/useCourseDashboard";

const CoursesManagement = () => {
  const {
    topicInterest, trendingKeywords,
  } = useCourseDashboard();

  return (
    <DashboardSkeleton
      title="Course Insights"
      sections={[
        {
          key: "stats",
          className: "stats-grid",
          slots: [
            {
              key: "enrol",
              node: <AggregateStatsCard 
              title="Enrollment Rate" />,
            },
            {
              key: "complete",
              node: <AggregateStatsCard 
              title="Completion Rate" 
              />,
            },
            {
              key: "time",
              node: <AggregateStatsCard 
              title="Average Completion Time" 
              />,
            },
            {
              key: "best-course",
              node: <AggregateStatsCard 
              title="Best Performing Course" 

              />,
            },
          ],
        },
        {
          key: "bottom",
          className: "keyword-burnout-grid",
          slots: [
            {
              key: "trending-courses",
              node: <TrendingKeywordCard 
              title="Trending Courses" 
              />,
            },
            {
              key: "ranked-courses",
              node: <TrendingKeywordCard 
              title="Course Rankings" 
              />,
            },
          ],
        },
        {
          key: "charts",
          className: "full-width-grid",
          style: { gridAutoRows: "600px" },
          slots: [
            {
              key: "completion-distribution",
              node:
                <BurnoutRiskCard
                  title="Course Completion Distribution"
                />,
              
            },
          ],
        },
      ]}
    />
  );
};


export default CoursesManagement;