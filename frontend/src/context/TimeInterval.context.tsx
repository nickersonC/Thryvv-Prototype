import { useContext, createContext, useState, ReactNode } from "react";
import { TimeInterval } from "../types/timeInterval";

const now = new Date();
const year = now.getFullYear();
const month = now.getMonth();

const defaultTimeInterval: TimeInterval = {
  granularity: "month",
  start: new Date(year, month, 1),
  end: new Date(year, month + 1, 1),
  label: "This Month",
  anchorDate: now,
};

// Observer Pattern (Frontend Data Synchronization)
// - Motivation: Multiple dashboard widgets depend on the same slice of time to resolve data fetching
// - Problem solved: Avoids prop drilling TimeInterval through page -> section -> potentially future card trees
// - Maintainability/extensibility: Any new component can subscribe via useTimeInterval(), so if in the future we add new components down the component tree, instead of prop drilling down they can just subscribe to the context

const timeIntervalContext = createContext<{
  timeInterval: TimeInterval;
  setTimeInterval: (timeInterval: TimeInterval) => void;
} | null>(null);

export const TimeIntervalProvider = ({
  children,
  initialTimeInterval = defaultTimeInterval,
}: {
  children: ReactNode;
  initialTimeInterval?: TimeInterval;
}) => {
  // Publisher state: when timeInterval changes, all subscribers re-render
  const [timeInterval, setTimeInterval] =
    useState<TimeInterval>(initialTimeInterval);
  return (
    <timeIntervalContext.Provider value={{ timeInterval, setTimeInterval }}>
      {children}
    </timeIntervalContext.Provider>
  );
};

export const useTimeInterval = () => {
  // Subscriber hook: custom hook for components to use to subscribe to timeInterval context
  const context = useContext(timeIntervalContext);
  if (!context) {
    throw new Error(
      "useTimeInterval must be used within a TimeIntervalProvider",
    );
  }
  return context;
};
