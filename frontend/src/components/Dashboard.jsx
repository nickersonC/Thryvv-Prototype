import React, { useState } from 'react';

export default function Dashboard() {
  return (
    <>
      {/* Welcome Section */}
      <section className="welcome-section">
        <h2 className="welcome-title">Welcome Alex</h2>
        <div className="view-filters">
                </div>
      </section>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
        </div>
        <div className="stat-card">
        </div>
        <div className="stat-card">
        </div>
        <div className="stat-card">
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        <div className="chart-card large">
        </div>
        <div className="chart-card small">
        </div>
      </div>

      {/* Keywords Section */}
      <div className="keywords-section">
        <div className="keywords-card">
        </div>
      </div>
    </>
  );
}