import React, { useState } from 'react';

const Overview = ({ filters = ['All', 'Today', 'Week', 'Month'] }) => {
  const [activeFilter, setActiveFilter] = useState(filters[0]);
  
  return (
    <div className="page-container">
      {/* Welcome Section */}
      <section className="welcome-section">
        <h2 className="welcome-title">Welcome Alex</h2>
        <div className="view-filters">
          
        </div>
      </section>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          {/* Add your stat card content here */}
          {/* Example: Active Users card */}
        </div>
        <div className="stat-card">
          {/* Engagement Rate card */}
        </div>
        <div className="stat-card">
          {/* Overall Mood card */}
        </div>
        <div className="stat-card">
          {/* Course Completion card */}
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        <div className="chart-card large">
          {/* Participation Trends chart */}
        </div>
        <div className="chart-card small">
          {/* Topic Interest Snapshot chart */}
        </div>
      </div>

      {/* Keywords Section */}
      <div className="keywords-section">
        <div className="keywords-card">
          {/* Trending Keywords content */}
        </div>
      </div>
    </div>
  );
}

export default Overview;