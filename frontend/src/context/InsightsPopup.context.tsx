import { createContext, ReactNode, useContext, useState } from "react";
import { AggregateMetricKey } from "../types/aggregate";

type InsightsPopupContextValue = {
  activeMetricKey: AggregateMetricKey | null;
  openInsights: (metricKey: AggregateMetricKey) => void;
  closeInsights: () => void;
};

const insightsPopupContext = createContext<InsightsPopupContextValue | null>(
  null,
);

export const InsightsPopupProvider = ({
  children,
}: {
  children: ReactNode;
}) => {
  const [activeMetricKey, setActiveMetricKey] =
    useState<AggregateMetricKey | null>(null);

  const openInsights = (metricKey: AggregateMetricKey) => {
    setActiveMetricKey(metricKey);
  };

  const closeInsights = () => {
    setActiveMetricKey(null);
  };

  return (
    <insightsPopupContext.Provider
      value={{ activeMetricKey, openInsights, closeInsights }}
    >
      {children}
    </insightsPopupContext.Provider>
  );
};

export const useInsightsPopup = () => {
  const context = useContext(insightsPopupContext);
  if (!context) {
    throw new Error(
      "useInsightsPopup must be used within an InsightsPopupProvider",
    );
  }
  return context;
};
