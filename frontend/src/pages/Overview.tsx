import React, { useMemo, useState } from "react";
import AggregateStatsCard from "../components/AggregateStatsCard/AggregateStatsCard";
import PieChart from "../components/PieChartCard/PieChartCard";
import TimeSelectorNav from "../components/TimeSelectorNav/TimeSelectorNav";
import PieChartCard from "../components/PieChartCard/PieChartCard";
import type { TimeInterval } from "../components/TimeSelectorNav/types";
import DashboardLayout from "../components/Dashboard/DashboardLayout";
// const Overview = ({ filters = ["All", "Today", "Week", "Month"] }) => {
//   const [activeFilter, setActiveFilter] = useState(filters[0]);
//   const [timeInterval, setTimeInterval] = useState<TimeInterval | null>(null);
//   const minSelectableDate = useMemo(() => new Date(2016, 0, 1), []);
//   const maxSelectableDate = useMemo(() => new Date(), []);
//   return (
//     <div className="page-container">
//       {/* Welcome Section */}
//       <section className="welcome-section">
//         <h2 className="welcome-title">Welcome Alex</h2>
//         <div className="view-filters">
//           <TimeSelectorNav
//             startDate={minSelectableDate}
//             endDate={maxSelectableDate}
//             initialGranularity="month"
//             weekStartsOn={1}
//             onIntervalChange={setTimeInterval}
//           />
//         </div>
//       </section>

//       {/* Stats Grid */}
//       <div className="stats-grid">
//         <div className="stat-card">
//           <AggregateStatsCard />
//         </div>
//         <div className="stat-card">
//           <AggregateStatsCard title="Engagement Rate" />
//         </div>
//         <div className="stat-card">
//           <AggregateStatsCard title="Mood" />
//         </div>
//         <div className="stat-card">
//           <AggregateStatsCard title="Course Completion" />
//         </div>
//       </div>

//       {/* Charts Grid */}
//       <div className="charts-grid">
//         <div className="chart-card large">
//           {/* Participation Trends chart */}
//         </div>
//         <div className="chart-card small">
//           {/* Topic Interest Snapshot chart */}
//           <PieChartCard />
//         </div>
//       </div>

//       {/* Keywords Section */}
//       <div className="keywords-section">
//         <div className="keywords-card">{/* Trending Keywords content */}</div>
//       </div>
//     </div>
//   );
// };

const Overview = () => {
  return (
    <div className="page-container">
      <DashboardLayout />
    </div>
  );
};
export default Overview;
