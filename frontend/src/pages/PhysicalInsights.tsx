import React from "react";
import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  AggregateStatsCard,
  LineChartCard,
  PieChartCard,
  TrendingKeywordCard,
  BurnoutRiskCard,
  DistributionCard
} from "../components/Cards";
import { usePhysicalDashboard } from "../services/hooks/usePhysicalDashboard";

const PhysicalInsights = () => {
  const {
    
  } = usePhysicalDashboard();

  return (
    <DashboardSkeleton
      title="Physical Insights"
      sections={[
        {
          key: "stats",
          className: "stats-grid",
          slots: [
            {
              key: "engagement",
              node:
                <AggregateStatsCard
                  title="Log Rate"
                />
              
            },
            {
              key: "total-steps",
              node:
                <AggregateStatsCard
                  title="Total Steps"
                />
              
            },
            {
              key: "average-steps",
              node:
                <AggregateStatsCard
                  title="Average Steps"
                />
              
            },
            {
              key: "average-water",
              node:
                <AggregateStatsCard
                  title="Average Water Intake"
                />
            
            },
          ],
        },
        {
          key: "charts",
          className: "full-width-grid",
          style: { gridAutoRows: "600px" },
          slots: [
            {
              key: "physical-distribution",
              node:
                <DistributionCard
              />
            },
          ],
        },
      ]}
    />
    );
  };

export default PhysicalInsights;