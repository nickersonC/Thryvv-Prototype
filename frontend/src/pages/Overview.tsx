import React from "react";
import Dashboard from "../components/Dashboard/Dashboard";
import { TimeIntervalProvider } from "../context/TimeInterval.context";

export default function Overview() {
  return (
    <TimeIntervalProvider>
      <Dashboard />
    </TimeIntervalProvider>
  );
}
