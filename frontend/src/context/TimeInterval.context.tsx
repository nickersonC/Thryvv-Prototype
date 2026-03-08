import { useContext, createContext, useState, ReactNode } from "react";
import { TimeInterval, Granularity } from "../types/timeInterval";

const now = new Date();
const year = now.getFullYear();
const month = now.getMonth();

const defaultTimeInterval: TimeInterval = {
  granularity: "month",
  start: new Date(year, month, 1),
  end: new Date(year, month + 1, 0),
  label: "This Month",
  anchorDate: now,
};

const timeIntervalContext = createContext<{
  timeInterval: TimeInterval;
  setTimeInterval: (timeInterval: TimeInterval) => void;
} | null>(null);

export const TimeIntervalProvider = ({ children }: { children: ReactNode }) => {
  const [timeInterval, setTimeInterval] =
    useState<TimeInterval>(defaultTimeInterval);
  return (
    <timeIntervalContext.Provider value={{ timeInterval, setTimeInterval }}>
      {children}
    </timeIntervalContext.Provider>
  );
};

export const useTimeInterval = () => {
  const context = useContext(timeIntervalContext);
  if (!context) {
    throw new Error(
      "useTimeInterval must be used within a TimeIntervalProvider",
    );
  }
  return context;
};
