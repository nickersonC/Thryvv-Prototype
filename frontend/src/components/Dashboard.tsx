import React, { useMemo, useState } from "react";
import AggregateStatsCard from "./Cards/AggregateStatsCard";
import TimeSelectorNav from "./TimeSelectorNav/TimeSelectorNav";
import PieChartCard from "./Cards/PieChartCard";
import type { TimeInterval } from "./TimeSelectorNav/types";
import TrendingKeywordCard from "./Cards/TrendingKeywordCard";
import BurnoutRiskCard from "./Cards/BurnoutRiskCard";
import LineChartCard from "./Cards/LineChartCard";

interface DashboardProps {
  title?: string;
  filters?: string[];
}

const Dashboard = ({
  title = "Welcome Alex",
  filters = ["All", "Today", "Week", "Month"],
}: DashboardProps) => {
  const [activeFilter, setActiveFilter] = useState(filters[0]);
  const [timeInterval, setTimeInterval] = useState<TimeInterval | null>(null);
  const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
  const maxSelectableDate = useMemo(() => new Date(), []);

  return (
    
    <div className="page-container">
      {/* Welcome Section */}
      <section className="page-title-section">
        <h2 className="page-title">{title}</h2>
        <div className="view-filters">
          <TimeSelectorNav
            startDate={minSelectableDate}
            endDate={maxSelectableDate}
            initialGranularity="month"
            weekStartsOn={1}
            onIntervalChange={setTimeInterval}
          />
        </div>
      </section>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          <AggregateStatsCard />
        </div>
        <div className="stat-card">
          <AggregateStatsCard title="Engagement Rate" />
        </div>
        <div className="stat-card">
          <AggregateStatsCard title="Mood" />
        </div>
        <div className="stat-card">
          <AggregateStatsCard title="Course Completion" />
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        <LineChartCard title="Participation Trends" />
        <PieChartCard title="Topic Interest Snapshot" />
      </div>

      {/* Keywords Section */}
      <div className="keyword-burnout-grid">
        <div className="keywords-section">
          <TrendingKeywordCard title="Trending Keywords" />
        </div>
        <div className="burnout-section">
          <BurnoutRiskCard title="Burnout Risk" />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;