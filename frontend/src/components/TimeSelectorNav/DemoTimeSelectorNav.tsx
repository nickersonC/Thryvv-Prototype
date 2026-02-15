import { useState } from "react";
import TimeSelectorNav from "./TimeSelectorNav";
import type { TimeInterval } from "./types";

const serializeInterval = (interval: TimeInterval | null) => {
  if (!interval) {
    return null;
  }
  return {
    ...interval,
    start: interval.start.toISOString(),
    end: interval.end.toISOString(),
    anchorDate: interval.anchorDate.toISOString(),
  };
};

const DemoTimeSelectorNav = () => {
  const [interval, setInterval] = useState<TimeInterval | null>(null);

  return (
    <div style={{ padding: "2rem", maxWidth: 1000, margin: "0 auto" }}>
      <h2 style={{ marginTop: 0 }}>Time Selector Demo</h2>
      <TimeSelectorNav
        startDate={new Date(2016, 0, 1)}
        endDate={new Date()}
        onIntervalChange={setInterval}
      />

      <h3 style={{ marginTop: "1.5rem" }}>Emitted Interval</h3>
      <pre
        style={{
          background: "#111827",
          color: "#f9fafb",
          padding: "12px",
          borderRadius: "8px",
          overflowX: "auto",
        }}
      >
        {JSON.stringify(serializeInterval(interval), null, 2)}
      </pre>
    </div>
  );
};

export default DemoTimeSelectorNav;
